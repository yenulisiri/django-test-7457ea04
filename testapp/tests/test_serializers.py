from django.test import TestCase
from rest_framework.test import APITestCase
from django.contrib.auth.models import User
from testapp.models import Calculation
from testapp.serializers import CalculationSerializer

class SerializerTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='test@example.com',
            password='testpass123'
        )
        self.valid_data = {
            'num1': 10.0,
            'num2': 5.0,
            'operation': 'add'
        }
        self.invalid_data = {
            'num1': 'abc',
            'num2': 5.0,
            'operation': 'add'
        }
        self.divide_by_zero_data = {
            'num1': 10.0,
            'num2': 0.0,
            'operation': 'divide'
        }
        self.overflow_data = {
            'num1': 1.7976931348623157e+308,
            'num2': 1.7976931348623157e+308,
            'operation': 'add'
        }

    def test_serializer_valid_data(self):
        serializer = CalculationSerializer(data=self.valid_data)
        self.assertTrue(serializer.is_valid())
        calculation = serializer.save()
        self.assertEqual(calculation.result, 15.0)

    def test_serializer_invalid_data(self):
        serializer = CalculationSerializer(data=self.invalid_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)

    def test_serializer_divide_by_zero(self):
        serializer = CalculationSerializer(data=self.divide_by_zero_data)
        self.assertFalse(serializer.is_valid())
        self.assertIn('non_field_errors', serializer.errors)
        self.assertEqual(serializer.errors['non_field_errors'][0], 'Division by zero is not allowed.')

    def test_serializer_overflow(self):
        serializer = CalculationSerializer(data=self.overflow_data)
        self.assertTrue(serializer.is_valid())  # The overflow case will not trigger a validation error here
        serializer = CalculationSerializer(data=self.overflow_data)
        if serializer.is_valid():
           calculation = serializer.create(serializer.validated_data)
           self.assertEqual(calculation.result, float('inf'))