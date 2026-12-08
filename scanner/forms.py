from django import forms
from .accessibility import validate_scan_url, ScanError

class WebsiteScanForm(forms.Form): 
    url = forms.URLField( # field with placeholder and auto complition
        label="Enter the website URL",
        max_length=2048,
        widget=forms.URLInput(
            attrs={
                "placeholder": "https://example.com",
                "autocomplete": "url",
            }
        ),
    )

    def clean_url(self): # validate the submitted website URL.
        url = self.cleaned_data["url"]
        try:   # make sure it is a safe url
            return validate_scan_url(url)
        except ScanError as error:
            raise forms.ValidationError(str(error)) from error # if scanning error show error