function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let cookie of cookies) {
            cookie = cookie.trim();
            if (cookie.startsWith(name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

const csrfToken = getCookie('csrftoken');

function handleToggleComplete(button) {
    const taskId = button.dataset.taskId;
    if (!taskId) return;
    const card = button.closest('.task-card');
    const wasCompleted = card?.dataset.completed === 'true';

    fetch(`/tasks/${taskId}/toggle/`, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': csrfToken,
            'X-Requested-With': 'XMLHttpRequest',
        },
    })
        .then(response => {
            if (!response.ok) {
                throw new Error('Unable to update task status');
            }
            return response.json();
        })
        .then(data => {
            if (data.completed !== undefined) {
                updateTaskCard(card, data.completed, button);
                moveDashboardCard(card, data.completed);
                updateProgress(card, wasCompleted, data.completed);
            }
        })
        .catch(() => {
            if (button.matches('input[type="checkbox"]')) {
                button.checked = wasCompleted;
            }
            alert('Task status could not be updated. Please try again.');
        });
}

function updateTaskCard(card, completed, control) {
    if (!card) return;
    card.dataset.completed = completed ? 'true' : 'false';
    card.classList.toggle('task-completed', completed);

    card.querySelectorAll('.task-title, .task-description').forEach(element => {
        element.classList.toggle('text-decoration-line-through', completed);
        element.classList.toggle('text-muted', completed || element.classList.contains('task-description'));
    });

    const statusLabel = card.querySelector('.task-status-label');
    if (statusLabel) {
        statusLabel.textContent = completed ? 'Completed' : 'Pending';
        statusLabel.classList.toggle('text-bg-success', completed);
        statusLabel.classList.toggle('text-bg-warning', !completed);
    }

    if (control.matches('button')) {
        control.textContent = completed ? 'Uncomplete' : 'Complete';
        control.classList.toggle('btn-warning', completed);
        control.classList.toggle('btn-success', !completed);
    } else if (control.matches('input[type="checkbox"]')) {
        control.checked = completed;
    }
}

function moveDashboardCard(card, completed) {
    if (!card) return;
    const completedTasks = document.getElementById('completedTasks');
    if (completed && completedTasks && !completedTasks.contains(card)) {
        completedTasks.prepend(card);
        return;
    }

    if (!completed && completedTasks?.contains(card)) {
        const taskDate = card.dataset.taskDate;
        const selectedDate = card.dataset.selectedDate;
        const target = taskDate === selectedDate
            ? document.getElementById('todayTasks')
            : document.getElementById('upcomingTasks');
        target?.prepend(card);
    }
}

function updateProgress(card, wasCompleted, completed) {
    const progress = document.getElementById('completionProgress');
    if (!progress || wasCompleted === completed) return;
    if (card?.dataset.taskDate !== card?.dataset.selectedDate) return;

    const total = parseInt(progress.dataset.total || '0', 10);
    const completedCount = parseInt(progress.dataset.completed || '0', 10);
    if (!total) return;

    const nextCompleted = Math.max(0, Math.min(total, completedCount + (completed ? 1 : -1)));
    const next = Math.round((nextCompleted / total) * 100);
    progress.dataset.completed = `${nextCompleted}`;
    progress.style.width = `${next}%`;
    progress.setAttribute('aria-valuenow', `${next}`);
    progress.textContent = `${next}% complete`;
}

function confirmDeleteLinks() {
    document.querySelectorAll('.confirm-delete').forEach(link => {
        link.addEventListener('click', event => {
            if (!confirm('Are you sure you want to delete this task?')) {
                event.preventDefault();
            }
        });
    });
}

function bindCompletionButtons() {
    document.querySelectorAll('.complete-task-btn, .complete-task-checkbox').forEach(button => {
        button.addEventListener('click', () => handleToggleComplete(button));
    });
}

window.addEventListener('DOMContentLoaded', () => {
    bindCompletionButtons();
    confirmDeleteLinks();
});
