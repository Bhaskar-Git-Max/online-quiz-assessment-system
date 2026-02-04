#from django.shortcuts import render
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Quiz


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def quiz_list(request):
    quizzes = Quiz.objects.filter(status='Published')

    data = []
    for q in quizzes:
        data.append({
            "id": str(q.id),
            "title": q.title,
            "description": q.description,
        })

    return Response(data)

# Create your views here.
