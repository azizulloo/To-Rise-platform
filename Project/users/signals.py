from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth import get_user_model
from .models import Profile

User = get_user_model()


@receiver(post_save, sender=User)
def create_or_update_user_profile(sender, instance, created, **kwargs):
    role = Profile.ROLE_ADMIN if instance.is_superuser or instance.is_staff else Profile.ROLE_STUDENT

    if created:
        Profile.objects.create(user=instance, role=role)
    else:
        profile, _ = Profile.objects.get_or_create(user=instance)
        if instance.is_superuser or instance.is_staff:
            profile.role = Profile.ROLE_ADMIN
        profile.save()