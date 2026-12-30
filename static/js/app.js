const modal = document.getElementById("ticketModal");

function openTicket() {
    if (modal) modal.classList.add("show");
}

function closeTicket() {
    if (modal) modal.classList.remove("show");
}

document.addEventListener("DOMContentLoaded", () => {
    // TICKET CREATION
    const ticketForm = document.getElementById("ticketForm");

    if (ticketForm) {
        ticketForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const data = Object.fromEntries(new FormData(ticketForm).entries());

            try {
                const response = await fetch("/api/tickets", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify(data)
                });

                const result = await response.json();

                if (!response.ok) {
                    alert(result.error || "Ticket creation failed.");
                    return;
                }

                alert("Ticket created successfully!");
                window.location.reload();
            } catch (error) {
                alert("Unable to connect to server.");
            }
        });
    }

    // CLOSE TICKET MODAL
    document.querySelectorAll(".close").forEach(button => {
        button.addEventListener("click", closeTicket);
    });

    if (modal) {
        modal.addEventListener("click", event => {
            if (event.target === modal) closeTicket();
        });
    }

    // CHATBOT
    const chatForm = document.getElementById("chatForm");
    const chatInput = document.getElementById("chatInput");
    const chatMessages = document.getElementById("chatMessages");

    if (chatForm && chatInput && chatMessages) {
        chatForm.addEventListener("submit", async (event) => {
            event.preventDefault();

            const message = chatInput.value.trim();
            if (!message) return;

            addMessage(message, "user");
            chatInput.value = "";

            try {
                const response = await fetch("/api/chat", {
                    method: "POST",
                    headers: {"Content-Type": "application/json"},
                    body: JSON.stringify({message})
                });

                const result = await response.json();

                if (!response.ok) {
                    addMessage("Sorry, I couldn't process your message.", "bot");
                    return;
                }

                addMessage(result.reply || result.response || result.message || "I'm here to help!", "bot");
            } catch (error) {
                addMessage("Unable to connect to the support server.", "bot");
            }
        });
    }

    function addMessage(message, sender) {
        const bubble = document.createElement("div");
        bubble.className = "bubble " + sender;
        bubble.textContent = message;
        chatMessages.appendChild(bubble);
        chatMessages.scrollTop = chatMessages.scrollHeight;
    }
});
