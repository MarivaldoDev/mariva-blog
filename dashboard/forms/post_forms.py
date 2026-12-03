from typing import ClassVar

from django import forms

from blog.models import Post


class PostStartForm(forms.ModelForm):
    class Meta:
        model = Post
        fields: ClassVar[list[str]] = ["title", "category"]
        labels: ClassVar[dict[str, str]] = {
            "title": "Título do post",
            "category": "Categoria",
        }
        widgets: ClassVar[dict[str, forms.Widget]] = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Digite o título do post",
                    "autofocus": True,
                }
            ),
            "category": forms.Select(attrs={"class": "form-control"}),
        }

    def clean_title(self) -> str:
        title = self.cleaned_data["title"]
        if Post.objects.filter(title=title).exists():
            raise forms.ValidationError("Um post com este título já existe.")
        return title


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        fields: ClassVar[list[str]] = [
            "title",
            "content",
            "category",
            "status",
        ]
        labels: ClassVar[dict[str, str]] = {
            "title": "Título",
            "content": "Conteúdo",
            "category": "Categoria",
            "status": "Status",
        }

        widgets: ClassVar[dict[str, forms.Widget]] = {
            "title": forms.TextInput(
                attrs={
                    "class": "form-control",
                    "placeholder": "Digite o título do post",
                }
            ),
            "content": forms.Textarea(attrs={"class": "form-control", "rows": 18}),
            "category": forms.Select(attrs={"class": "form-control"}),
            "status": forms.RadioSelect(attrs={"class": "status-radio"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        status_field = self.fields["status"]
        if not isinstance(status_field, forms.ChoiceField):
            raise TypeError("O campo status precisa ser um ChoiceField.")
        status_field.choices = [
            (Post.Status.DRAFT, "Rascunho"),
            (Post.Status.PUBLISHED, "Publicado"),
        ]

    def clean(self) -> dict[str, str]:
        cleaned_data = super().clean()
        if not cleaned_data:
            return {}

        title = cleaned_data.get("title")
        if title:
            duplicate_titles = Post.objects.filter(title=title)
            if self.instance.pk:
                duplicate_titles = duplicate_titles.exclude(pk=self.instance.pk)
            if duplicate_titles.exists():
                raise forms.ValidationError("Um post com este título já existe.")

        return cleaned_data
