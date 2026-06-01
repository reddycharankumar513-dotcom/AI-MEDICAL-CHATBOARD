const uploadForm = document.querySelector("#uploadForm");
const imageInput = document.querySelector("#imageInput");
const preview = document.querySelector("#preview");
const predictionTitle = document.querySelector("#predictionTitle");
const riskBadge = document.querySelector("#riskBadge");
const meterFill = document.querySelector("#meterFill");
const confidenceText = document.querySelector("#confidenceText");
const modelLabel = document.querySelector("#modelLabel");
const explanation = document.querySelector("#explanation");
const recommendations = document.querySelector("#recommendations");
const reportLink = document.querySelector("#reportLink");
const chatForm = document.querySelector("#chatForm");
const chatInput = document.querySelector("#chatInput");
const chatLog = document.querySelector("#chatLog");

let latestResult = null;

imageInput.addEventListener("change", () => {
  const file = imageInput.files[0];
  if (!file) return;

  preview.src = URL.createObjectURL(file);
  preview.style.display = "block";
});

uploadForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const button = uploadForm.querySelector("button");
  const file = imageInput.files[0];

  if (!file) return;

  button.disabled = true;
  button.textContent = "Analyzing...";

  const formData = new FormData();
  formData.append("file", file);

  try {
    const response = await fetch("/api/predict", {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Prediction failed.");
    }

    latestResult = await response.json();
    renderPrediction(latestResult);
    addMessage("bot", `Prediction ready: ${latestResult.disease}. Ask me what it means or what to do next.`);
  } catch (error) {
    addMessage("bot", error.message);
  } finally {
    button.disabled = false;
    button.textContent = "Analyze Image";
  }
});

chatForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = chatInput.value.trim();
  if (!question) return;

  addMessage("user", question);
  chatInput.value = "";

  const payload = {
    question,
    disease: latestResult?.disease || null,
    risk_level: latestResult?.risk_level || null,
  };

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await response.json();
    addMessage("bot", data.answer);
  } catch {
    addMessage("bot", "I could not answer that right now. Please try again.");
  }
});

function renderPrediction(result) {
  predictionTitle.textContent = result.disease.replace("_", " ");
  riskBadge.textContent = `${result.risk_level} Risk`;
  riskBadge.className = "badge";

  if (result.risk_level.toLowerCase() === "moderate") {
    riskBadge.classList.add("moderate");
  } else if (result.risk_level.toLowerCase() === "high") {
    riskBadge.classList.add("high");
  }

  meterFill.style.width = `${Math.min(result.confidence, 100)}%`;
  confidenceText.textContent = `Confidence: ${result.confidence.toFixed(2)}%`;
  modelLabel.textContent = result.model_label;
  explanation.textContent = result.explanation;

  recommendations.replaceChildren(
    ...result.recommendations.map((item) => {
      const li = document.createElement("li");
      li.textContent = item;
      return li;
    }),
  );

  reportLink.href = `/api/report/${result.prediction_id}`;
  reportLink.classList.remove("disabled");
}

function addMessage(role, text) {
  const message = document.createElement("div");
  message.className = `message ${role}`;
  message.textContent = text;
  chatLog.append(message);
  chatLog.scrollTop = chatLog.scrollHeight;
}

