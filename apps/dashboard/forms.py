from django import forms

from .models import Notice


class NoticeForm(forms.ModelForm):
    class Meta:
        model = Notice
        fields = ("title", "target_role", "content")
        widgets = {
            "content": forms.Textarea(attrs={"rows": 4}),
        }
