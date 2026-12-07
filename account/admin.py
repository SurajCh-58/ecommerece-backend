from django import forms
from django.contrib import admin
from django.contrib.auth.admin import GroupAdmin as BaseGroupAdmin
from django.contrib.auth.models import Group
from django.utils.html import format_html

from allauth.account.models import EmailAddress
from unfold.admin import ModelAdmin, StackedInline
from unfold.decorators import display
from unfold.forms import (
    AdminPasswordChangeForm,
    UserChangeForm,
    UserCreationForm,
)

from account.models import Profile, User


# Unregister default admin models
admin.site.unregister(Group)
admin.site.unregister(EmailAddress)


# Premium image widget (custom template)
class PremiumImageWidget(forms.ClearableFileInput):
    template_name = "account/widgets/premium_image.html"


# Profile form
class ProfileForm(forms.ModelForm):
    class Meta:
        model = Profile
        fields = ["profile_image", "address", "contact"]

        widgets = {
            "profile_image": PremiumImageWidget(),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields["address"].required = False
        self.fields["contact"].required = False


# Profile inline inside User admin
class ProfileInline(StackedInline):
    model = Profile
    form = ProfileForm

    fk_name = "user"
    extra = 0
    max_num = 1
    can_delete = False

    fields = [
        "profile_image",
        "address",
        "contact",
    ]


# Group admin
@admin.register(Group)
class GroupAdmin(BaseGroupAdmin, ModelAdmin):
    pass


# User admin
@admin.register(User)
class UserAdmin(ModelAdmin):

    list_display = [
        "username",
        "full_name",
        "email",
        "is_active",
        "is_staff",
        "is_superuser",
    ]

    form = UserChangeForm
    add_form = UserCreationForm
    change_password_form = AdminPasswordChangeForm

    inlines = [ProfileInline]


# Profile admin
@admin.register(Profile)
class ProfileAdmin(ModelAdmin):

    form = ProfileForm

    list_display = [
        "user",
        "image_preview",
        "address",
        "contact",
    ]

    fields = [
        "profile_image",
        "address",
        "contact",
    ]

    @display(description="Photo")
    def image_preview(self, obj):
        if obj.profile_image:
            return format_html(
                '<img src="{}" alt="Profile" '
                'style="width:40px;height:40px;border-radius:50%;'
                'object-fit:cover;border:1px solid rgba(128,128,128,.3);">',
                obj.profile_image.url,
            )

        # Fallback circle with the user's first letter when there is no image
        initial = (str(obj.user)[:1] or "?").upper()
        return format_html(
            '<div style="width:40px;height:40px;border-radius:50%;'
            'display:flex;align-items:center;justify-content:center;'
            'background:rgba(128,128,128,.2);font-weight:600;">{}</div>',
            initial,
        )