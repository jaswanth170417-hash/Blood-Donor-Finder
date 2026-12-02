from django import forms
from django.utils import timezone
from accounts.locations import get_india_locations
from .models import BloodRequest


def location_widget(level, placeholder):
    return forms.Select(
        attrs={
            "data-location-level": level,
            "data-placeholder": placeholder,
        }
    )


class BloodRequestForm(forms.ModelForm):
    state = forms.ChoiceField(
        choices=(),
        widget=location_widget("state", "Select state / union territory"),
    )
    district = forms.ChoiceField(
        choices=(),
        widget=location_widget("district", "Select district"),
    )
    city = forms.ChoiceField(
        choices=(),
        widget=location_widget("city", "Select city"),
    )
    other_city = forms.CharField(
        required=False,
        label="City name",
        widget=forms.TextInput(attrs={"autocomplete": "address-level2"}),
    )
    area = forms.CharField(
        required=False,
        label="Area / street (optional)",
        max_length=200,
    )

    class Meta:
        model = BloodRequest
        fields = (
            "patient_name", "blood_group", "hospital_name", "contact_number",
            "required_date", "description",
        )
        widgets = {
            "required_date": forms.DateInput(attrs={"type": "date"}),
            "description": forms.Textarea(attrs={"rows": 4}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        locations = get_india_locations()
        state = self.data.get("state", "") if self.is_bound else ""
        district = self.data.get("district", "") if self.is_bound else ""
        self.fields["state"].choices = [("", "Select state / union territory")] + [
            (name, name) for name in locations["states"]
        ]
        self.fields["district"].choices = [("", "Select district")] + [
            (name, name) for name in locations["districts"].get(state, [])
        ]
        city_choices = [("", "Select city")] + [
            (name, name) for name in locations["cities"].get(state, {}).get(district, [])
        ]
        city_choices.append(("__other__", "My city is not listed"))
        self.fields["city"].choices = city_choices
        self.order_fields(
            [
                "patient_name", "blood_group", "hospital_name", "state",
                "district", "city", "other_city", "area", "contact_number",
                "required_date", "description",
            ]
        )

    def clean(self):
        cleaned_data = super().clean()
        if cleaned_data.get("city") == "__other__":
            city_name = cleaned_data.get("other_city", "").strip()
            if not city_name:
                self.add_error("other_city", "Enter the city where blood is needed.")
            else:
                cleaned_data["city"] = city_name
        city = cleaned_data.get("city")
        if city and city != "__other__":
            location = ", ".join(
                part
                for part in (
                    cleaned_data.get("area", "").strip(),
                    city,
                    cleaned_data.get("district", ""),
                    cleaned_data.get("state", ""),
                )
                if part
            )
            if len(location) > 200:
                self.add_error("area", "The combined location must be 200 characters or fewer.")
        return cleaned_data

    def save(self, commit=True):
        instance = super().save(commit=False)
        parts = [
            self.cleaned_data.get("area", "").strip(),
            self.cleaned_data["city"],
            self.cleaned_data["district"],
            self.cleaned_data["state"],
        ]
        instance.location = ", ".join(part for part in parts if part)
        if commit:
            instance.save()
        return instance

    def clean_required_date(self):
        date = self.cleaned_data["required_date"]
        if date < timezone.localdate():
            raise forms.ValidationError("Required date cannot be in the past.")
        return date
