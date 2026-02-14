document.addEventListener('DOMContentLoaded', () => {
    const tasksElement = document.getElementById('tasks');
    const completedTasksElement = document.getElementById('completed-tasks');
    const addTaskButton = document.getElementById('add-task');

    const tasks = [];
    const completedTasks = [];

    function renderTasks() {
        tasksElement.innerHTML = '';
        tasks.forEach((task, index) => {
            const li = document.createElement('li');
            li.textContent = `${task.name} - Due: ${task.dueDate}`;
            const completeBtn = document.createElement('button');
            completeBtn.textContent = 'Complete';
            completeBtn.onclick = () => completeTask(index);
            const editBtn = document.createElement('button');
            editBtn.textContent = 'Edit';
            editBtn.onclick = () => editTask(index);
            const deleteBtn = document.createElement('button');
            deleteBtn.textContent = 'Delete';
            deleteBtn.onclick = () => deleteTask(index);
            li.appendChild(completeBtn);
            li.appendChild(editBtn);
            li.appendChild(deleteBtn);
            tasksElement.appendChild(li);
        });
    }

    function renderCompletedTasks() {
        completedTasksElement.innerHTML = '';
        completedTasks.forEach((task) => {
            const li = document.createElement('li');
            li.textContent = `${task.name} - Completed on: ${task.completedDate}`;
            completedTasksElement.appendChild(li);
        });
    }

    function addTask() {
        const name = prompt('Enter task name:');
        const frequency = prompt('Enter task frequency:');
        const dueDate = prompt('Enter next due date:');
        if (name && dueDate) {
            tasks.push({ name, frequency, dueDate });
            renderTasks();
        }
    }

    function completeTask(index) {
        const task = tasks.splice(index, 1)[0];
        task.completedDate = new Date().toLocaleDateString();
        completedTasks.push(task);
        renderTasks();
        renderCompletedTasks();
    }

    function editTask(index) {
        const name = prompt('Edit task name:', tasks[index].name);
        const frequency = prompt('Edit task frequency:', tasks[index].frequency);
        const dueDate = prompt('Edit next due date:', tasks[index].dueDate);
        if (name && dueDate) {
            tasks[index] = { name, frequency, dueDate };
            renderTasks();
        }
    }

    function deleteTask(index) {
        tasks.splice(index, 1);
        renderTasks();
    }

    addTaskButton.addEventListener('click', addTask);

    renderTasks();
    renderCompletedTasks();
});