
const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function (event) {
    event.preventDefault();

    const email = document.getElementById("email").value.trim();
    const password = document.getElementById("password").value;
    const message = document.getElementById("message");

    message.textContent = "Logging in...";
    message.style.color = "#60a5fa";

    try {
        const response = await fetch("http://localhost:3000/api/login", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({
                email,
                password
            })
        });

        const result = await response.json();

        message.textContent = result.message;

        if (response.ok) {
            message.style.color = "#60a5fa";

            localStorage.setItem(
                "signconnectUser",
                JSON.stringify(result.user)
            );

            setTimeout(() => {
                window.location.href = "index.html";
            }, 1000);
        } else {
            message.style.color = "#ff6b6b";
        }

    } catch (error) {
        message.textContent = "Server connection failed!";
        message.style.color = "#ff6b6b";
        console.error(error);
    }
});
