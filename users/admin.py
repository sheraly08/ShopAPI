from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

# Register your models here.
from users.models import CustomUser


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    list_display = ["id", "email", "is_active"]
    ordering = ("email",)
    fieldsets = (
        ("General", {"fields": ("email", "password")}),
        ("Personal info", {"fields": ("is_active", "married", "is_staff", "birthdate")}),
    )
    add_fieldsets = (
        (
            None,
            {
                "classes": ("wide",),
                "fields": ("email", "usable_password", "password1", "password2", "is_active"),
            },
        ),
    )
    readonly_fields = ["married"]
    search_fields = ["email"]
    list_filter = ["id"]
    list_editable = ["is_active"]
