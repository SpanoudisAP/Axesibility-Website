from django import forms
from .accessibility import validate_scan_url, ScanError

class WebsiteScanForm(forms.Form):
    url = forms.URLField(
        label="Enter the website URL",
        max_length=2048,
        widget=forms.URLInput(
            attrs={
                "placeholder": "https://example.com",
                "autocomplete": "url",
            }
        ),
    )

    def clean_url(self):
        """Validate the submitted website URL."""
        url = self.cleaned_data["url"]

        try:
            return validate_scan_url(url)
        except ScanError as error:
            raise forms.ValidationError(str(error)) from error