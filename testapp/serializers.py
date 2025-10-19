from django.contrib.auth.models import User
from rest_framework import serializers
from .models import Calculation

class CalculationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Calculation
        fields = ['id', 'num1', 'num2', 'operation', 'result', 'timestamp']

    def validate(self, data):
        """
        Check that num1 and num2 are numbers and the operation is valid.
        """
        try:
            float(data['num1'])
            float(data['num2'])
        except ValueError:
            raise serializers.ValidationError("Both num1 and num2 must be numbers.")

        valid_operations = ['add', 'subtract', 'multiply', 'divide']
        if data['operation'] not in valid_operations:
            raise serializers.ValidationError("Invalid operation. Must be one of: add, subtract, multiply, divide")

        if data['operation'] == 'divide' and float(data['num2']) == 0:
           raise serializers.ValidationError("Division by zero is not allowed.")

        return data

    def create(self, validated_data):
        num1 = validated_data['num1']
        num2 = validated_data['num2']
        operation = validated_data['operation']

        if operation == 'add':
            result = num1 + num2
        elif operation == 'subtract':
            result = num1 - num2
        elif operation == 'multiply':
            result = num1 * num2
        elif operation == 'divide':
            result = num1 / num2
        else:
            raise serializers.ValidationError("Invalid operation.")

        return Calculation.objects.create(num1=num1, num2=num2, operation=operation, result=result)