import ipaddress
import socket
from urllib.parse import urlsplit
from pathlib import Path
from playwright.sync_api import (  
    sync_playwright,
    TimeoutError as PlaywrightTimeoutError, 
    Error as PlaywrightError,
)

NAVIGATION_TIMEOUT_MS = 20000 # scanner resource limits
AXE_TIMEOUT_MS = 30000
MAX_HTML_BYTES = 5 * 1024 * 1024

class ScanError(Exception): # Error message
    pass

AXE_CORE_PATH = ( #use local axe-core
    Path(__file__).resolve().parent
    / "static"
    / "scanner"
    / "vendor"
    / "axe.min.js"
)

def validate_scan_url(url): # valideting URL tha are not safe
    if not is_safe_browser_request(url):
        raise ScanError(" Invalid or unsafe website. Only public HTTP and HTTPS websites using standard ports are supported.")
    return url

def is_safe_browser_request(url):
    try:
        parsed = urlsplit(url) # check if it is http/https
        if parsed.scheme not in ("http", "https"):
            return False
        hostname = parsed.hostname

        if not hostname:
            return False
        hostname = hostname.lower().rstrip(".")

        if parsed.username is not None or parsed.password is not None: # rejects embedded usernames or passwords
            return False

        if (hostname == "localhost" or hostname.endswith(".localhost")): # reject local hostnames
            return False
        
        port = parsed.port # validate the port
        if port not in (None, 80, 443):
            return False

        try: # check IP addresses derectly (no DNS)
            address = ipaddress.ip_address(hostname)
        except ValueError:
            address = None

        if address is not None:
            return address.is_global and not address.is_multicast

        resolved = socket.getaddrinfo( # resolve domain names to check destination IP addresses
            hostname,
            port or ( 443 if parsed.scheme == "https" else 80),
            type=socket.SOCK_STREAM,
        )

        if not resolved:
            return False
        
        for result in resolved: # every resolved address must be public or multicast
            resolved_ip = result[4][0]
            address = ipaddress.ip_address(resolved_ip)
            if not address.is_global or address.is_multicast:
                return False
        return True

    except (ValueError, OSError): # reject malformed URLs and failed DNS
        return False

def handle_browser_request(route): # validates browser and blocks rederection
    response = None
    try:
        if not is_safe_browser_request(route.request.url):
            route.abort("blockedbyclient")
            return

        response = route.fetch(  # gets resource without following redirects
            max_redirects=0,
            timeout=NAVIGATION_TIMEOUT_MS,
        )

        if 300 <= response.status < 400 and response.status != 304: # block redirect responses, allowing 304
            route.abort("blockedbyclient")
            return

        route.fulfill(response=response) # return valied response to browser
    except PlaywrightError:
        try:
            route.abort("failed")
        except PlaywrightError:
            pass

    finally:
        if response is not None:
            try:
                response.dispose()
            except PlaywrightError:
                pass

def validate_help_url(url): # only Deque University links
    if not isinstance(url, str):
        return ""
    try:
        parsed = urlsplit(url)

        if (
            parsed.scheme == "https"
            and parsed.hostname == "dequeuniversity.com"
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        ):
            return url
        
    except ValueError:
        pass
    return ""

def scan_website(url): 
    validate_scan_url(url)
    try:
        with sync_playwright() as playwright: # launch Chromium without showing
            browser = playwright.chromium.launch(headless=True)
            context = None

            try:  
                context = browser.new_context(service_workers="block", accept_downloads=False, bypass_csp=True,) # create isolated browser context
                context.route("**/*", handle_browser_request) # stops browser requests for URL security checks
                context.route_web_socket( "**/*", lambda websocket: websocket.close()) # websockets immidiatly get closed
                page = context.new_page()
                page.set_default_timeout(NAVIGATION_TIMEOUT_MS) # timeout 20000
                page.goto(url, wait_until="domcontentloaded", timeout=NAVIGATION_TIMEOUT_MS,)
                if not is_safe_browser_request(page.url):
                    raise ScanError("The website redirected to an unsafe address.")
                html = page.content()
                if len(html.encode("utf-8")) > MAX_HTML_BYTES:
                    raise ScanError("The website HTML is too large to scan.")  # check size of loaded HTML document
                
                page.add_script_tag(path=str(AXE_CORE_PATH)) # load axe-core 

                # run accessibility checks
                results = page.evaluate("""
                    async (timeoutMs) => {
                        let timeoutId;
                        try {
                            return await Promise.race([
                                axe.run(document),
                                new Promise((resolve, reject) => {
                                    timeoutId = setTimeout(
                                        () => reject(
                                            new Error("AXE_SCAN_TIMEOUT")
                                        ),
                                        timeoutMs
                                    );
                                })
                            ]);
                        } finally {
                            clearTimeout(timeoutId);
                        }
                    }
                    """,
                AXE_TIMEOUT_MS,
                )

                violations = []
                passes = []
                incomplete = []

                for rule in results["violations"]: # stores failed rules, affected elements and gives guidance
                    violations.append({
                        "id": rule["id"],
                        "impact": rule["impact"],
                        "description": rule["description"],
                        "help": rule["help"],
                        "help_url": validate_help_url(rule.get("helpUrl")),
                        "tags": rule["tags"],
                        "nodes": [
                            {
                                "target": node["target"],
                                "failure_summary": node.get(
                                    "failureSummary", ""
                                )
                            }
                            for node in rule["nodes"]
                        ]
                    })

                for rule in results["passes"]: # record successes and amout 
                    passes.append({
                        "id": rule["id"],
                        "description": rule["description"],
                        "nodes_count": len(rule["nodes"])
                    })

                for rule in results["incomplete"]: # record inconclusive result, need manual review
                    incomplete.append({
                        "id": rule["id"],
                        "impact": rule["impact"],
                        "description": rule["description"],
                        "help": rule["help"],
                        "help_url": validate_help_url(rule.get("helpUrl")),
                        "nodes_count": len(rule["nodes"])
                    })

                return { # seperates based on severity, not by count
                    "url": url,
                    "violations": violations,
                    "passes": passes,
                    "incomplete": incomplete,
                    "summary": {
                        "critical": sum(
                            1 for item in violations
                            if item["impact"] == "critical"
                        ),
                        "serious": sum(
                            1 for item in violations
                            if item["impact"] == "serious"
                        ),
                        "moderate": sum(
                            1 for item in violations
                            if item["impact"] == "moderate"
                        ),
                        "minor": sum(
                            1 for item in violations
                            if item["impact"] == "minor"
                        ),
                        "passed": len(passes),
                        "manual_review": len(incomplete)
                    }
                }
            finally: # close browser, even if scan fails
                try:
                    if context is not None:
                        context.close()
                finally:
                    browser.close()

    except ScanError:
        raise

    except PlaywrightTimeoutError as error:
        raise ScanError(
            "The website took too long to load."
        ) from error

    except PlaywrightError as error:
        if "AXE_SCAN_TIMEOUT" in str(error):
            raise ScanError(
                "Accessibility analysis exceeded the time limit."
            ) from error

        raise ScanError(
            "The browser could not complete the website scan."
        ) from error
