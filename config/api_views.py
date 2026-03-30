from celery.result import AsyncResult
from rest_framework import permissions
from rest_framework.response import Response
from rest_framework.views import APIView


class ApiRootView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request, *args, **kwargs):
        return Response({
            'service': 'procurement-backend',
            'version': '2.0.0',
            'docs': {
                'swagger': '/api/schema/swagger-ui/',
                'redoc': '/api/schema/redoc/',
            },
            'frontend': 'http://localhost:3000',
            'mailhog': 'http://localhost:8025',
            'api_root': '/api/v1/',
        })


class TaskStatusView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request, task_id, *args, **kwargs):
        task_result = AsyncResult(task_id)
        payload = {
            'task_id': task_id,
            'state': task_result.state,
            'ready': task_result.ready(),
            'successful': task_result.successful() if task_result.ready() else False,
            'result': task_result.result if task_result.ready() else None,
        }
        return Response(payload)
