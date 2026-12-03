from typing import ClassVar

from django import forms

from .models import Image


class ImageForm(forms.ModelForm):
    class Meta:
        model = Image
        fields: ClassVar = ["image"]
