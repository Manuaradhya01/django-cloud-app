from django.shortcuts import get_object_or_404
from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib import messages
from .models import Deployment


@login_required
def home(request):
    all_deployments = Deployment.objects.filter(user=request.user)

    total_deployments = all_deployments.count()
    running_deployments = all_deployments.filter(status='Running').count()
    pending_deployments = all_deployments.filter(status='Pending').count()
    failed_deployments = all_deployments.filter(status='Failed').count()

    search_query = request.GET.get('search', '')
    status_filter = request.GET.get('status', '')

    deployments = all_deployments.order_by('-created_at')

    if search_query:
        deployments = deployments.filter(
            application_name__icontains=search_query
        )

    if status_filter in ['Pending', 'Running', 'Failed']:
        deployments = deployments.filter(status=status_filter)

    return render(request, 'portal/home.html', {
        'deployments': deployments,
        'total_deployments': total_deployments,
        'running_deployments': running_deployments,
        'pending_deployments': pending_deployments,
        'failed_deployments': failed_deployments,
        'search_query': search_query,
        'status_filter': status_filter,
    })

def register(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)

        if form.is_valid():
            form.save()
            messages.success(request, 'Registration successful!')
            return redirect('login')
    else:
        form = UserCreationForm()

    return render(request, 'portal/register.html', {'form': form})

def create_deployment(request):
    if request.method == 'POST':
        application_name = request.POST.get('application_name')
        if not application_name or not application_name.strip():
          messages.error(request, 'Application name is required.')
          return redirect('create_deployment')
        
        environment = request.POST.get('environment')
        if environment not in ['Development', 'Testing', 'Production']:
          messages.error(request, 'Please select a valid environment.')
          return redirect('create_deployment')
        
        server_ip = request.POST.get('server_ip') or None

        Deployment.objects.create(
            user=request.user,
            application_name=application_name,
            environment=environment,
            server_ip=server_ip,
            status='Pending'
        )

        return redirect('home')

    return render(request, 'portal/create_deployment.html')

def update_deployment_status(request, deployment_id):
    if request.method == 'POST':
        deployment = get_object_or_404(
            Deployment,
            id=deployment_id,
            user=request.user
        )

        status = request.POST.get('status')

        if status in ['Pending', 'Running', 'Failed']:
            deployment.status = status
            deployment.save(update_fields=['status'])

    return redirect('home')

def deployment_details(request, deployment_id):
      deployment = get_object_or_404(
        Deployment,
        id=deployment_id,
        user=request.user
      )

      return render(
        request,
        'portal/deployment_details.html',
        {'deployment': deployment}
      )