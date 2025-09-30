from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Q
from django.contrib.auth.decorators import login_required
from .forms import UploadFileForm
from .models import UploadedFile

@login_required
def file_list(request):
    query = request.GET.get('q')
    if query:
        files = UploadedFile.objects.filter(file__icontains=query).order_by('-uploaded_at')
    else:
        files = UploadedFile.objects.all().order_by('-uploaded_at')
    return render(request, 'file_list.html', {'files': files, 'query': query})

@login_required
def change_password(request):
    if request.method == 'POST':
        form = PasswordChangeForm(user=request.user, data=request.POST)
        if form.is_valid():
            user = form.save()
            update_session_auth_hash(request, user)
            return redirect('file_list')
    else:
        form = PasswordChangeForm(user=request.user)
    return render(request, 'change_password.html', {'form': form})

@login_required
def upload_file(request):
    if request.method == 'POST':
        form = UploadFileForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            # For AJAX: return 200 OK
            if request.headers.get('x-requested-with') == 'XMLHttpRequest':
                from django.http import JsonResponse
                return JsonResponse({'success': True})
            return redirect('file_list')
    else:
        form = UploadFileForm()
    return render(request, 'upload.html', {'form': form})
@login_required
def delete_file(request, pk):
    file = get_object_or_404(UploadedFile, pk=pk)
    if request.method == "POST":
        file.file.delete()  # delete from media folder
        file.delete()       # delete from database
        return redirect('file_list')
    return render(request, 'delete_file.html', {'file': file})
