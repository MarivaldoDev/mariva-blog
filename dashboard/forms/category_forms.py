from typing import ClassVar

from django import forms

from blog.models import Category


class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields: ClassVar[list[str]] = ["name"]

        widgets: ClassVar[dict[str, forms.Widget]] = {
            "name": forms.TextInput(attrs={"class": "form-control"}),
        }

    def clean_name(self) -> str:
        name = self.cleaned_data["name"]
        if Category.objects.filter(name=name).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError("Já existe uma categoria com este nome.")
        return name
