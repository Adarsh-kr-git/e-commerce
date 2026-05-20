from django import forms

from .models import Brand, Category


class ProductFilterForm(forms.Form):
    q = forms.CharField(required=False)
    category = forms.ModelChoiceField(queryset=Category.objects.filter(is_active=True), required=False)
    brand = forms.ModelChoiceField(queryset=Brand.objects.all(), required=False)
    min_price = forms.DecimalField(required=False, min_value=0)
    max_price = forms.DecimalField(required=False, min_value=0)
    rating = forms.DecimalField(required=False, min_value=0, max_value=5)
    sort = forms.ChoiceField(
        required=False,
        choices=[
            ('', 'Featured'),
            ('price', 'Price: low to high'),
            ('-price', 'Price: high to low'),
            ('-created_at', 'Newest'),
            ('-rating', 'Top rated'),
        ],
    )
