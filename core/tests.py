from django.test import TestCase
from django.urls import reverse
from django.contrib.auth import get_user_model
from .forms import ProductForm, PriceOfferForm

class AccessTests(TestCase):
    def setUp(self):
        self.user = get_user_model().objects.create_user(username='member', password='test-password-only')
        self.staff = get_user_model().objects.create_user(username='staff', password='test-password-only', is_staff=True)

    def test_anonymous_cannot_create_client(self):
        self.assertEqual(self.client.get(reverse('create_client')).status_code, 302)

    def test_member_cannot_list_clients(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('client_list')).status_code, 403)

    def test_staff_can_list_clients(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('client_list')).status_code, 200)

    def test_staff_can_open_project_form(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('create_project')).status_code, 200)

    def test_member_cannot_create_maintenance(self):
        self.client.force_login(self.user)
        self.assertEqual(self.client.get(reverse('create_maintenance_request')).status_code, 403)

    def test_negative_product_price(self):
        form = ProductForm(data={'name':'Test','description':'Test','price':'-1','stock_quantity':0,'unit':'unit'})
        self.assertFalse(form.is_valid())
        self.assertIn('price', form.errors)

    def test_excess_discount(self):
        form = PriceOfferForm(data={'discount':'101'})
        self.assertFalse(form.is_valid())
        self.assertIn('discount', form.errors)

    def test_public_registration_disabled(self):
        self.assertEqual(self.client.get(reverse('register')).status_code, 403)

    def test_status_requires_post(self):
        self.client.force_login(self.staff)
        self.assertEqual(self.client.get(reverse('update_maintenance_status', args=[1])).status_code, 405)
