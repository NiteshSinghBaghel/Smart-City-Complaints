from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from .models import Complaint


class SmartCityComplaintTests(TestCase):
    """End-to-end tests for Citizen and Admin workflows and security rules."""

    def setUp(self):
        self.citizen1 = User.objects.create_user(
            username='citizen1',
            first_name='Aarav',
            last_name='Sharma',
            email='aarav@example.com',
            password='StrongPassword123!',
        )
        self.citizen2 = User.objects.create_user(
            username='citizen2',
            first_name='Priya',
            last_name='Verma',
            email='priya@example.com',
            password='StrongPassword123!',
        )
        self.admin_user = User.objects.create_user(
            username='cityadmin',
            first_name='City',
            last_name='Admin',
            email='admin@example.com',
            password='AdminPassword123!',
            is_staff=True,
            is_superuser=True,
        )
        self.complaint1 = Complaint.objects.create(
            user=self.citizen1,
            category='Garbage Collection',
            location='MG Road, Sector 4',
            description='Garbage bin has not been cleared for three days.',
            status='Pending',
        )
        self.complaint2 = Complaint.objects.create(
            user=self.citizen2,
            category='Water Supply',
            location='Nehru Nagar, Lane 2',
            description='Low water pressure in the morning supply hours.',
            status='In Progress',
        )

    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Smart City Complaint System')
        self.assertContains(response, 'Garbage Collection')

    def test_citizen_registration_success_and_duplicate_email(self):
        response = self.client.post(reverse('register'), {
            'username': 'newcitizen',
            'first_name': 'Rohan',
            'last_name': 'Patel',
            'email': 'rohan@example.com',
            'password1': 'ComplexPass987!',
            'password2': 'ComplexPass987!',
        })
        self.assertRedirects(response, reverse('login'))
        self.assertTrue(User.objects.filter(username='newcitizen').exists())

        # Duplicate email should fail validation
        dup_response = self.client.post(reverse('register'), {
            'username': 'anothercitizen',
            'first_name': 'Test',
            'last_name': 'User',
            'email': 'rohan@example.com',
            'password1': 'ComplexPass987!',
            'password2': 'ComplexPass987!',
        })
        self.assertEqual(dup_response.status_code, 200)
        self.assertFalse(User.objects.filter(username='anothercitizen').exists())

    def test_citizen_login_and_logout(self):
        login_response = self.client.post(reverse('login'), {
            'username': 'citizen1',
            'password': 'StrongPassword123!',
        })
        self.assertRedirects(login_response, reverse('dashboard'))

        logout_response = self.client.post(reverse('logout'))
        self.assertRedirects(logout_response, reverse('home'))

    def test_submit_complaint_and_validation(self):
        self.client.login(username='citizen1', password='StrongPassword123!')

        # Invalid submission (too short)
        bad_response = self.client.post(reverse('submit_complaint'), {
            'category': 'Road Damage',
            'location': 'AB',
            'description': 'Short',
        })
        self.assertEqual(bad_response.status_code, 200)
        self.assertEqual(Complaint.objects.filter(user=self.citizen1).count(), 1)

        # Valid submission
        good_response = self.client.post(reverse('submit_complaint'), {
            'category': 'Road Damage',
            'location': 'Station Road, Near Bridge',
            'description': 'Large pothole causing traffic congestion near the bridge.',
        })
        self.assertRedirects(good_response, reverse('my_complaints'))
        new_complaint = Complaint.objects.get(location='Station Road, Near Bridge')
        self.assertEqual(new_complaint.status, 'Pending')
        self.assertEqual(new_complaint.user, self.citizen1)

    def test_citizen_complaint_visibility_and_isolation(self):
        self.client.login(username='citizen1', password='StrongPassword123!')

        my_list = self.client.get(reverse('my_complaints'))
        self.assertContains(my_list, 'MG Road, Sector 4')
        self.assertNotContains(my_list, 'Nehru Nagar, Lane 2')

        own_detail = self.client.get(reverse('complaint_detail', args=[self.complaint1.id]))
        self.assertEqual(own_detail.status_code, 200)

        other_detail = self.client.get(reverse('complaint_detail', args=[self.complaint2.id]))
        self.assertEqual(other_detail.status_code, 403)

    def test_dashboard_statistics_dynamic(self):
        self.client.login(username='citizen1', password='StrongPassword123!')
        Complaint.objects.create(
            user=self.citizen1,
            category='Streetlight Issues',
            location='Park Avenue',
            description='Streetlight pole #12 is not working at night.',
            status='Resolved',
        )
        response = self.client.get(reverse('dashboard'))
        self.assertEqual(response.context['total_count'], 2)
        self.assertEqual(response.context['pending_count'], 1)
        self.assertEqual(response.context['in_progress_count'], 0)
        self.assertEqual(response.context['resolved_count'], 1)

    def test_admin_access_restrictions(self):
        # Anonymous user redirected to login
        anon_resp = self.client.get(reverse('admin_dashboard'))
        self.assertRedirects(anon_resp, f"{reverse('login')}?next={reverse('admin_dashboard')}")

        # Regular citizen gets 403 Forbidden
        self.client.login(username='citizen1', password='StrongPassword123!')
        self.assertEqual(self.client.get(reverse('admin_dashboard')).status_code, 403)
        self.assertEqual(
            self.client.post(reverse('update_status', args=[self.complaint1.id]), {'status': 'Resolved'}).status_code,
            403,
        )
        self.assertEqual(
            self.client.post(reverse('delete_complaint', args=[self.complaint1.id])).status_code,
            403,
        )

    def test_admin_can_view_update_and_delete_complaints(self):
        self.client.login(username='cityadmin', password='AdminPassword123!')

        dash = self.client.get(reverse('admin_dashboard'))
        self.assertEqual(dash.status_code, 200)
        self.assertEqual(dash.context['total_count'], 2)
        self.assertEqual(dash.context['pending_count'], 1)
        self.assertEqual(dash.context['in_progress_count'], 1)
        self.assertEqual(dash.context['resolved_count'], 0)

        # Update status
        update_resp = self.client.post(
            reverse('update_status', args=[self.complaint1.id]),
            {'status': 'Resolved'},
        )
        self.assertRedirects(update_resp, reverse('admin_dashboard'))
        self.complaint1.refresh_from_db()
        self.assertEqual(self.complaint1.status, 'Resolved')

        # Delete complaint
        del_resp = self.client.post(reverse('delete_complaint', args=[self.complaint2.id]))
        self.assertRedirects(del_resp, reverse('admin_dashboard'))
        self.assertFalse(Complaint.objects.filter(id=self.complaint2.id).exists())
