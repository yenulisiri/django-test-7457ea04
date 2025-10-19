from django.test import TestCase
from rest_framework.test import APITestCase, APIClient
from rest_framework import status
from django.urls import reverse
from django.contrib.auth.models import User
from testapp.models import Calculation

class ViewTests(APITestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.calculate_url = reverse('calculator')
        self.history_url = reverse('calculation-history')

    def test_post_endpoint_add_two_positive_floats(self):
        data = {'num1': 2.5, 'num2': 3.7, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 6.2)

    def test_post_endpoint_add_positive_and_negative_floats(self):
        data = {'num1': 5.0, 'num2': -2.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 3.0)

    def test_post_endpoint_reject_non_numeric_input(self):
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_post_endpoint_handle_overflow(self):
        data = {'num1': 1.7976931348623157e+308, 'num2': 1.7976931348623157e+308, 'operation': 'add'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED) # It creates successfully, and the result is "inf"
        self.assertEqual(response.data['result'], float('inf'))

    def test_post_endpoint_subtract_two_positive_floats(self):
        data = {'num1': 10.5, 'num2': 5.2, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.3)

    def test_post_endpoint_subtract_larger_from_smaller(self):
        data = {'num1': 2.5, 'num2': 7.8, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.3)

    def test_post_endpoint_subtract_invalid_operand_data_type(self):
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'subtract'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_post_endpoint_subtract_missing_operand(self):
        data = {'num1': 7.2, 'operation': 'subtract'}  # Missing num2
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('num2', response.data)

    def test_post_endpoint_multiply_two_positive_floats(self):
        data = {'num1': 2.5, 'num2': 4.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 10.0)

    def test_post_endpoint_multiply_positive_and_negative_float(self):
        data = {'num1': 3.0, 'num2': -2.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -6.0)

    def test_post_endpoint_reject_multiply_non_numeric_input(self):
        data = {'num1': 'abc', 'num2': 5.0, 'operation': 'multiply'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_post_endpoint_divide_two_positive_floats(self):
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], 5.0)

    def test_post_endpoint_divide_negative_float_by_positive_float(self):
        data = {'num1': -10.0, 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['result'], -5.0)

    def test_post_endpoint_attempt_to_divide_by_zero(self):
        data = {'num1': 10.0, 'num2': 0.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_post_endpoint_divide_with_non_numeric_input(self):
        data = {'num1': 'abc', 'num2': 2.0, 'operation': 'divide'}
        response = self.client.post(self.calculate_url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('non_field_errors', response.data)

    def test_get_endpoint_retrieve_last_calculation(self):
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'add'}
        self.client.post(self.calculate_url, data, format='json')
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 12.0)

    def test_get_endpoint_no_calculations_performed(self):
        response = self.client.get(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_delete_endpoint_clear_calculation_history(self):
        data = {'num1': 10.0, 'num2': 2.0, 'operation': 'add'}
        self.client.post(self.calculate_url, data, format='json')
        response = self.client.delete(self.calculate_url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertEqual(Calculation.objects.count(), 0)

    def test_calculation_history_api_view(self):
        Calculation.objects.create(num1=5.0, num2=2.0, operation='add', result=7.0)
        Calculation.objects.create(num1=10.0, num2=3.0, operation='subtract', result=7.0)

        response = self.client.get(self.history_url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 2)

    def test_calculation_detail_api_view_get(self):
        calculation = Calculation.objects.create(num1=5.0, num2=2.0, operation='add', result=7.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})

        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['result'], 7.0)

    def test_calculation_detail_api_view_get_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)

    def test_calculation_detail_api_view_delete(self):
        calculation = Calculation.objects.create(num1=5.0, num2=2.0, operation='add', result=7.0)
        url = reverse('calculation-detail', kwargs={'pk': calculation.pk})

        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)
        self.assertFalse(Calculation.objects.filter(pk=calculation.pk).exists())

    def test_calculation_detail_api_view_delete_not_found(self):
        url = reverse('calculation-detail', kwargs={'pk': 999})
        response = self.client.delete(url)
        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)