from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from .models import Calculation
from .serializers import CalculationSerializer

class CalculatorAPIView(APIView):
    """
    API View to perform basic calculations and store results.
    """

    def post(self, request):
        """
        Performs the calculation and stores the result.
        """
        serializer = CalculationSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    def get(self, request):
        """
        Returns the last calculation performed.
        """
        last_calculation = Calculation.objects.last()
        if last_calculation:
            serializer = CalculationSerializer(last_calculation)
            return Response(serializer.data)
        return Response({"message": "No calculations performed yet."}, status=status.HTTP_404_NOT_FOUND)

    def delete(self, request):
        """
        Clears all calculation history.  Resets to zero is accomplished by deleting all records.
        """
        Calculation.objects.all().delete()
        return Response({"message": "Calculator state cleared."}, status=status.HTTP_204_NO_CONTENT)

class CalculationHistoryAPIView(APIView):
    """
    API view to retrieve calculation history.
    """
    def get(self, request):
        """
        Retrieve all calculations.
        """
        calculations = Calculation.objects.all()
        serializer = CalculationSerializer(calculations, many=True)
        return Response(serializer.data)

class CalculationDetailAPIView(APIView):
    """
    API view to retrieve, update or delete a single calculation instance.
    """
    def get_object(self, pk):
        """
        Helper method to get the object with the primary key pk.
        """
        try:
            return Calculation.objects.get(pk=pk)
        except Calculation.DoesNotExist:
            return None

    def get(self, request, pk):
        """
        Retrieve a specific calculation by primary key.
        """
        calculation = self.get_object(pk)
        if calculation is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        serializer = CalculationSerializer(calculation)
        return Response(serializer.data)

    def delete(self, request, pk):
        """
        Delete a specific calculation by primary key.
        """
        calculation = self.get_object(pk)
        if calculation is None:
            return Response(status=status.HTTP_404_NOT_FOUND)

        calculation.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)