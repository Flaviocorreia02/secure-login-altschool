document.getElementById("loginForm").addEventListener("submit", async function(e) {
    e.preventDefault();

    const username = document.getElementById("username").value;
    const password = document.getElementById("password").value;
    const csrf_token = document.getElementById("csrf_token").value;

    const response = await fetch("/api/login", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            username: username,
            password: password,
            csrf_token: csrf_token
        })
    });

    const result = await response.json();

    const message = document.getElementById("message");

    if (result.success) {
        window.location.href = "/";
    } else {
        message.innerText = result.message;
    }
});
