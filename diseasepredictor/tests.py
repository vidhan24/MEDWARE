# diseasepredictor/tests.py
from django.test import TestCase
from django.contrib.auth import get_user_model

User = get_user_model()

class QuickCheck(TestCase):
    def test_user_creation(self):
        """
        Create a user in a resilient way that works with custom user models
        (username-only, email-required, or other shapes).
        """
        # Prepare identifying values
        uname = "checkuser"
        uemail = "checkuser@example.com"
        pwd = "p"

        created = None
        # Try several common create_user signatures
        try:
            created = User.objects.create_user(username=uname, email=uemail, password=pwd)
        except TypeError:
            try:
                # some custom user models expect positional args (username, email, password)
                created = User.objects.create_user(uname, uemail, pwd)
            except Exception:
                created = None
        except Exception:
            created = None

        # Fallback: manual create (set password correctly)
        if created is None:
            try:
                # Create minimal instance then set password
                fields = { }
                if 'username' in [f.name for f in User._meta.get_fields()]:
                    fields['username'] = uname
                if 'email' in [f.name for f in User._meta.get_fields()]:
                    fields.setdefault('email', uemail)
                # create instance (may still fail if other required fields exist)
                u = User(**fields)
                if hasattr(u, 'set_password'):
                    u.set_password(pwd)
                u.save()
                created = u
            except Exception:
                created = None

        # Build a lookup dict for assertion depending on available fields
        field_names = [f.name for f in User._meta.get_fields()]
        if 'username' in field_names:
            lookup = {'username': uname}
        elif 'email' in field_names:
            lookup = {'email': uemail}
        elif created is not None:
            lookup = {'pk': created.pk}
        else:
            lookup = {}

        # Final assertion: ensure a matching user exists
        self.assertTrue(User.objects.filter(**lookup).exists(), msg=f"User not found with lookup {lookup}; created={created}")

