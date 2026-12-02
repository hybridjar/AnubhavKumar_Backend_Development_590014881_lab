from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .models import Task


def task_list(request):
    """View: show every task, newest first."""
    tasks = Task.objects.all().order_by("-created_at")
    return render(request, "todo/task_list.html", {"tasks": tasks})


def add_task(request):
    """Create: show the form (GET) or save a new task (POST)."""
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        if title:
            Task.objects.create(title=title)
        return redirect("task_list")
    return render(request, "todo/add_task.html")


def edit_task(request, task_id):
    """Update: change the title of an existing task."""
    task = get_object_or_404(Task, pk=task_id)
    if request.method == "POST":
        title = request.POST.get("title", "").strip()
        if not title:
            return render(request, "todo/edit_task.html",
                          {"task": task, "error": "Title cannot be empty."}, status=400)
        task.title = title
        task.save(update_fields=["title"])
        return redirect("task_list")
    return render(request, "todo/edit_task.html", {"task": task})


@require_POST
def toggle_task(request, task_id):
    """Update: mark a task complete / incomplete."""
    task = get_object_or_404(Task, pk=task_id)
    task.completed = not task.completed
    task.save(update_fields=["completed"])
    return redirect("task_list")


@require_POST
def delete_task(request, task_id):
    """Delete: remove a task."""
    task = get_object_or_404(Task, pk=task_id)
    task.delete()
    return redirect("task_list")
