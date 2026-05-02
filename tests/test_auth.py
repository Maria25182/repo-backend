from django.test import TestCase
from django.contrib.auth.models import User
from django.urls import reverse
from django.test import Client
from authentication.models import CustomUser
from authentication.forms import CustomUserCreationForm
from authentication.security_utils import password_complexity_check, two_factor_authentication

class AuthenticationTestSuite(TestCase):
    def setUp(self):
        self.client = Client()
        self.valid_user_data = {
            'username': 'testuser',
            'email': 'testuser@example.com',
            'password1': 'StrongP@ssw0rd123!',
            'password2': 'StrongP@ssw0rd123!'
        }

    def test_user_registration_success(self):
        response = self.client.post(reverse('register'), self.valid_user_data)
        self.assertEqual(response.status_code, 302)
        self.assertTrue(CustomUser.objects.filter(username='testuser').exists())

    def test_user_registration_password_complexity(self):
        weak_password_data = self.valid_user_data.copy()
        weak_password_data['password1'] = 'weak'
        weak_password_data['password2'] = 'weak'
        
        response = self.client.post(reverse('register'), weak_password_data)
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'password1', 'Password does not meet complexity requirements')

    def test_password_complexity_check(self):
        self.assertTrue(password_complexity_check('StrongP@ssw0rd123!'))
        self.assertFalse(password_complexity_check('weak'))
        self.assertFalse(password_complexity_check('onlylowercase'))
        self.assertFalse(password_complexity_check('ONLYUPPERCASE'))
        self.assertFalse(password_complexity_check('NoSpecialChar123'))

    def test_two_factor_authentication_initial_setup(self):
        user = CustomUser.objects.create_user(
            username='2fauser', 
            email='2fauser@example.com', 
            password='SecurePass123!'
        )
        result = two_factor_authentication.setup_two_factor(user)
        self.assertTrue(result)
        self.assertTrue(hasattr(user, 'two_factor_secret'))

    def test_login_with_two_factor(self):
        user = CustomUser.objects.create_user(
            username='2fauser', 
            email='2fauser@example.com', 
            password='SecurePass123!'
        )
        two_factor_authentication.setup_two_factor(user)
        
        login_response = self.client.post(reverse('login'), {
            'username': '2fauser',
            'password': 'SecurePass123!'
        })
        self.assertEqual(login_response.status_code, 302)

    def test_invalid_login_attempts(self):
        CustomUser.objects.create_user(
            username='lockoutuser', 
            email='lockoutuser@example.com', 
            password='ValidPass123!'
        )

        # Simulate multiple failed login attempts
        for _ in range(5):
            self.client.post(reverse('login'), {
                'username': 'lockoutuser',
                'password': 'incorrectpassword'
            })

        # Verify account is locked after multiple failed attempts
        login_response = self.client.post(reverse('login'), {
            'username': 'lockoutuser',
            'password': 'ValidPass123!'
        })
        self.assertEqual(login_response.status_code, 403)

    def test_user_creation_form_validation(self):
        form_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password1': 'StrongP@ssw0rd123!',
            'password2': 'StrongP@ssw0rd123!'
        }
        form = CustomUserCreationForm(data=form_data)
        self.assertTrue(form.is_valid())

    def test_email_uniqueness(self):
        CustomUser.objects.create_user(
            username='existinguser', 
            email='unique@example.com', 
            password='ValidPass123!'
        )

        duplicate_email_data = self.valid_user_data.copy()
        duplicate_email_data['email'] = 'unique@example.com'
        
        response = self.client.post(reverse('register'), duplicate_email_data)
        self.assertEqual(response.status_code, 200)
        self.assertFormError(response, 'form', 'email', 'A user with that email already exists.')