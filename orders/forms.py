from django import forms


class CheckoutForm(forms.Form):
    full_name = forms.CharField(max_length=120)
    email = forms.EmailField()
    phone = forms.CharField(max_length=30)
    shipping_address = forms.CharField(widget=forms.Textarea(attrs={'rows': 4}))
    billing_address = forms.CharField(required=False, widget=forms.Textarea(attrs={'rows': 3}))
    city = forms.CharField(max_length=80)
    postal_code = forms.CharField(max_length=20)
