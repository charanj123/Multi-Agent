from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .celery_tasks import process_task_queue, generate_project_report


@api_view(['POST'])
def trigger_queue_processing(request):
    process_task_queue.delay()
    return Response({'message': 'Queue processing triggered'})


@api_view(['GET'])
def get_project_report(request, project_id):
    result = generate_project_report.delay(project_id)
    report = result.get(timeout=10)
    return Response(report)
