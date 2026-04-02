// Add task event listeners
document.addEventListener('DOMContentLoaded', function() {
    // Initialize dark mode
    initializeDarkMode();

    // Add task buttons
    const addTaskButtons = document.querySelectorAll('.btn-add-task');
    addTaskButtons.forEach(button => {
        button.addEventListener('click', function() {
            const form = this.closest('.add-task-form');
            const input = form.querySelector('.task-input');
            const date = input.dataset.date;
            const title = input.value.trim();

            if (!title) {
                alert('Please enter a task title');
                return;
            }

            addTask(title, date, form);
        });
    });

    // Allow Enter key to add task
    const taskInputs = document.querySelectorAll('.task-input');
    taskInputs.forEach(input => {
        input.addEventListener('keypress', function(e) {
            if (e.key === 'Enter') {
                this.closest('.add-task-form').querySelector('.btn-add-task').click();
            }
        });
    });

    // Task checkboxes
    const checkboxes = document.querySelectorAll('.task-checkbox');
    checkboxes.forEach(checkbox => {
        checkbox.addEventListener('change', function() {
            const taskItem = this.closest('.task-item');
            const taskId = taskItem.dataset.taskId;
            toggleTask(taskId, taskItem);
        });
    });

    // Delete task buttons
    const deleteButtons = document.querySelectorAll('.task-delete');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function() {
            const taskItem = this.closest('.task-item');
            const taskId = taskItem.dataset.taskId;
            if (confirm('Are you sure you want to delete this task?')) {
                deleteTask(taskId, taskItem);
            }
        });
    });

    // Edit task buttons
    const editButtons = document.querySelectorAll('.task-edit');
    editButtons.forEach(button => {
        button.addEventListener('click', function() {
            const taskItem = this.closest('.task-item');
            openEditModal(taskItem);
        });
    });

    // Modal close button
    const closeBtn = document.querySelector('.modal-close');
    closeBtn.addEventListener('click', closeEditModal);

    // Cancel edit button
    const cancelBtn = document.getElementById('cancelEdit');
    cancelBtn.addEventListener('click', closeEditModal);

    // Edit form submission
    const editForm = document.getElementById('editForm');
    editForm.addEventListener('submit', function(e) {
        e.preventDefault();
        saveTaskEdit();
    });

    // Close modal when clicking outside
    const modal = document.getElementById('editModal');
    window.addEventListener('click', function(e) {
        if (e.target === modal) {
            closeEditModal();
        }
    });

    // Theme toggle
    const themeToggle = document.getElementById('themeToggle');
    if (themeToggle) {
        themeToggle.addEventListener('click', toggleDarkMode);
    }
});

// Dark mode functions
function initializeDarkMode() {
    const isDarkMode = localStorage.getItem('darkMode') === 'true';
    if (isDarkMode) {
        document.body.classList.add('dark-mode');
        updateThemeButton();
    }
}

function toggleDarkMode() {
    document.body.classList.toggle('dark-mode');
    const isDarkMode = document.body.classList.contains('dark-mode');
    localStorage.setItem('darkMode', isDarkMode);
    updateThemeButton();
}

function updateThemeButton() {
    const themeToggle = document.getElementById('themeToggle');
    if (themeToggle) {
        themeToggle.textContent = document.body.classList.contains('dark-mode') ? '☀️' : '🌙';
    }
}

// Modal functions
let currentEditingTaskId = null;

function openEditModal(taskItem) {
    currentEditingTaskId = taskItem.dataset.taskId;
    
    // Populate form (fetch full task data if needed)
    document.getElementById('editTitle').value = taskItem.querySelector('.task-title').textContent;
    document.getElementById('editDescription').value = taskItem.querySelector('.task-description')?.textContent || '';
    document.getElementById('editPriority').value = taskItem.dataset.priority;
    document.getElementById('editCategory').value = taskItem.dataset.category;
    document.getElementById('editNotes').value = '';  // Would need to fetch from API in production
    document.getElementById('editTime').value = 0;  // Would need to fetch from API in production
    
    document.getElementById('editModal').style.display = 'block';
}

function closeEditModal() {
    document.getElementById('editModal').style.display = 'none';
    currentEditingTaskId = null;
}

function saveTaskEdit() {
    if (!currentEditingTaskId) return;

    const updateData = {
        title: document.getElementById('editTitle').value,
        description: document.getElementById('editDescription').value,
        priority: document.getElementById('editPriority').value,
        category: document.getElementById('editCategory').value,
        notes: document.getElementById('editNotes').value,
        estimated_time: parseInt(document.getElementById('editTime').value) || 0
    };

    fetch(`/api/tasks/${currentEditingTaskId}`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify(updateData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            closeEditModal();
            location.reload();  // Reload to show updated task
        } else {
            alert('Error saving task: ' + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error saving task');
    });
}

function addTask(title, date, form) {
    fetch('/api/tasks', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json',
        },
        body: JSON.stringify({
            title: title,
            date: date,
            description: '',
            priority: 'medium',
            category: 'personal'
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            // Clear input
            form.querySelector('.task-input').value = '';
            
            // Reload page to show new task
            location.reload();
        } else {
            alert('Error adding task: ' + data.error);
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error adding task');
    });
}

function toggleTask(taskId, taskItem) {
    fetch(`/api/tasks/${taskId}/toggle`, {
        method: 'PUT',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            if (data.completed) {
                taskItem.classList.add('completed');
            } else {
                taskItem.classList.remove('completed');
            }
        } else {
            alert('Error toggling task: ' + (data.error || 'Unknown error'));
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error toggling task');
    });
}

function deleteTask(taskId, taskItem) {
    fetch(`/api/tasks/${taskId}`, {
        method: 'DELETE',
        headers: {
            'Content-Type': 'application/json',
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success) {
            taskItem.remove();
        } else {
            alert('Error deleting task');
        }
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Error deleting task');
    });
}
