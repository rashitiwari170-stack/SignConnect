
async function hashPassword(password) {
    const data = new TextEncoder().encode(password);
    const hash = await crypto.subtle.digest("SHA-256", data);

    return Array.from(new Uint8Array(hash))
        .map(byte => byte.toString(16).padStart(2, "0"))
        .join("");
}

const loginForm = document.getElementById("loginForm");

loginForm.addEventListener("submit", async function(event) {
    event.preventDefault();

    const email = document.getElementById("email").value.trim().toLowerCase();
    const password = document.getElementById("password").value;
    const message = document.getElementById("message");

    message.textContent = "Logging in...";
    message.style.color = "#60a5fa";

    try {
        const users = JSON.parse(
            localStorage.getItem("signconnectUsers") || "[]"
        );

        const passwordHash = await hashPassword(password);

        const user = users.find(
            user => user.email === email &&
                    user.passwordHash === passwordHash
        );

        if (!user) {
            message.textContent = "Invalid email or password!";
            message.style.color = "#ff6b6b";
            return;
        }

        localStorage.setItem("signconnectUser", JSON.stringify({
            name: user.name,
            email: user.email
        }));

        message.textContent = "Login successful!";
        message.style.color = "#60a5fa";

        setTimeout(() => {
            window.location.href = "index.html";
        }, 1000);

    } catch (error) {
        message.textContent = "Login failed. Please try again.";
        message.style.color = "#ff6b6b";
        console.error(error);
    }
});
