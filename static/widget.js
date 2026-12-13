const apiKey = document.currentScript.getAttribute("data-api-key");

const box = document.createElement("div");
box.innerHTML = `
<div id="saas-chat">
    <div id="chat-body"></div>
    <input id="chat-input" placeholder="Ask something..." />
</div>
`;
document.body.appendChild(box);

document.getElementById("chat-input").addEventListener("keydown", async (e) => {
    if (e.key === "Enter") {
        let msg = e.target.value;
        e.target.value = "";

        let res = await fetch("/api/chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                api_key: apiKey,
                message: msg
            })
        });

        let data = await res.json();
        document.getElementById("chat-body").innerHTML += `<p>${data.reply}</p>`;
    }
});
