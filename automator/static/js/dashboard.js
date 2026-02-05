async function submitTask(event) {
    event.preventDefault();

    const input = document.getElementById('task-input');
    const btn = document.getElementById('submit-btn');
    const message = input.value;

    if (!message) {
        alert("Please enter a task!");
        return;
    }

    // UI Feedback
    input.disabled = true;
    btn.classList.add('loading');
    btn.disabled = true;

    try {
        console.log("Sending request to /api/webhook/ with message:", message);
        const response = await fetch('/api/webhook/', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ message: message })
        });

        const data = await response.json();

        if (response.ok) {
            console.log('Task started:', data.task_id);
            input.value = '';
            // Ideally we'd poll for status, but for now just reload after a delay to show result
            // A real app would use WebSockets or polling
            setTimeout(() => {
                window.location.reload();
            }, 4000);
        } else {
            console.error("Server Error:", data);
            alert('Error from server: ' + (data.error || JSON.stringify(data)));
        }

    } catch (err) {
        console.error('Network/Script Error:', err);
        alert('Failed to connect to server. Check console for details.\nError: ' + err.message);
    } finally {
        input.disabled = false;
        btn.classList.remove('loading');
        btn.disabled = false;
        input.focus();
    }
}
