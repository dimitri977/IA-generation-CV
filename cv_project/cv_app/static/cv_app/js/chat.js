/**
 * CV Generation AI - Chat JavaScript
 */

document.addEventListener("DOMContentLoaded", () => {
  // Elements
  const chatForm = document.getElementById("chat-form")
  const messageInput = document.getElementById("message-input")
  const chatMessages = document.getElementById("chat-messages")
  const typingIndicator = document.getElementById("typing-indicator")
  const micBtn = document.getElementById("mic-btn")
  const sendBtn = document.getElementById("send-btn")
  const conversationId = document.getElementById("conversation-id").value
  const isVoiceInput = document.getElementById("is-voice")
  const cvForm = document.getElementById("cv-form")
  const quickPromptBtns = document.querySelectorAll(".quick-prompt-btn")

  // Speech Recognition
  let recognition = null
  let isRecording = false

  // Initialize Speech Recognition
  if ("webkitSpeechRecognition" in window || "SpeechRecognition" in window) {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
    recognition = new SpeechRecognition()
    recognition.continuous = false
    recognition.interimResults = true
    recognition.lang = "fr-FR"

    recognition.onstart = () => {
      isRecording = true
      micBtn.classList.add("btn-danger", "recording")
      micBtn.classList.remove("btn-outline-secondary")
      micBtn.innerHTML = '<i class="bi bi-mic-fill"></i>'
    }

    recognition.onend = () => {
      isRecording = false
      micBtn.classList.remove("btn-danger", "recording")
      micBtn.classList.add("btn-outline-secondary")
      micBtn.innerHTML = '<i class="bi bi-mic"></i>'
    }

    recognition.onresult = (event) => {
      let transcript = ""
      for (let i = event.resultIndex; i < event.results.length; i++) {
        transcript += event.results[i][0].transcript
      }
      messageInput.value = transcript

      // If final result, send message
      if (event.results[event.results.length - 1].isFinal) {
        isVoiceInput.value = "true"
        sendMessage()
      }
    }

    recognition.onerror = (event) => {
      console.error("Speech recognition error:", event.error)
      showError("Erreur de reconnaissance vocale. Veuillez réessayer.")
    }
  }

  // Microphone button click
  if (micBtn && recognition) {
    micBtn.addEventListener("click", () => {
      if (isRecording) {
        recognition.stop()
      } else {
        recognition.start()
      }
    })
  } else if (micBtn) {
    micBtn.disabled = true
    micBtn.title = "Reconnaissance vocale non supportée"
  }

  // Chat form submit
  if (chatForm) {
    chatForm.addEventListener("submit", (e) => {
      e.preventDefault()
      isVoiceInput.value = "false"
      sendMessage()
    })
  }

  // Quick prompts
  quickPromptBtns.forEach((btn) => {
    btn.addEventListener("click", function () {
      messageInput.value = this.dataset.prompt
      isVoiceInput.value = "false"
      sendMessage()
    })
  })

  // CV Generation form
  if (cvForm) {
    cvForm.addEventListener("submit", (e) => {
      e.preventDefault()
      generateCV()
    })
  }

  // Update CV preview periodically
  const cvPreviewInterval = setInterval(updateCVPreview, 3000)

  // Send message function
  async function sendMessage() {
    const message = messageInput.value.trim()
    if (!message) return

    // Disable input
    messageInput.disabled = true
    sendBtn.disabled = true

    // Add user message to chat
    addMessage("user", message)
    messageInput.value = ""

    // Show typing indicator
    typingIndicator.classList.add("active")
    scrollToBottom()

    try {
      const response = await fetch("/api/send-message/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCookie("csrftoken"),
        },
        body: JSON.stringify({
          message: message,
          conversation_id: conversationId,
          is_voice: isVoiceInput.value === "true",
        }),
      })

      const data = await response.json()

      if (data.error) {
        showError(data.error)
      } else {
        addMessage("assistant", data.response)

        // Show translation info if detected
        if (data.translated) {
          showInfo(`Langue détectée: ${data.detected_language}`)
        }

        if (data.cv_preview) {
          updateCVPreviewDisplay(data.cv_preview, data.completion_percentage)
        }
      }
    } catch (error) {
      console.error("Error:", error)
      showError("Erreur de connexion. Veuillez réessayer.")
    } finally {
      // Hide typing indicator
      typingIndicator.classList.remove("active")

      // Re-enable input
      messageInput.disabled = false
      sendBtn.disabled = false
      messageInput.focus()
    }
  }

  async function updateCVPreview() {
    try {
      const response = await fetch(`/api/cv-preview/${conversationId}/`)
      const data = await response.json()

      if (data.cv_data) {
        updateCVPreviewDisplay(data.cv_data, data.completion_percentage)
      }
    } catch (error) {
      console.error("Error updating CV preview:", error)
    }
  }

  function updateCVPreviewDisplay(cvData, percentage) {
    const previewContainer = document.getElementById("cv-preview-container")
    if (!previewContainer) return

    if (cvData.html_content && cvData.id) {
      previewContainer.innerHTML = `
        <div class="card shadow-sm mb-3">
          <div class="card-header d-flex justify-content-between align-items-center bg-light">
            <h6 class="mb-0"><i class="bi bi-pencil-square me-2"></i>Aperçu Éditable</h6>
            <button class="btn btn-sm btn-success" id="save-html-cv">
              <i class="bi bi-save me-1"></i>Sauvegarder
            </button>
          </div>
          <div class="card-body p-2" style="max-height: 600px; overflow-y: auto; background: #f8f9fa;">
            <div id="editable-cv-frame" class="bg-white shadow-sm p-4" style="min-height: 400px;">
              ${cvData.html_content}
            </div>
          </div>
        </div>
      `

      document.getElementById("save-html-cv")?.addEventListener("click", async function () {
        this.disabled = true
        this.innerHTML = '<span class="spinner-border spinner-border-sm"></span>'

        const content = document.getElementById("editable-cv-frame").innerHTML
        try {
          const response = await fetch(`/api/update-cv-html/${cvData.id}/`, {
            method: "POST",
            headers: {
              "Content-Type": "application/json",
              "X-CSRFToken": getCookie("csrftoken"),
            },
            body: JSON.stringify({ html_content: content }),
          })
          const result = await response.json()
          if (result.success) {
            showSuccess("Modifications enregistrées !")
          } else {
            showError(result.error || "Erreur lors de la sauvegarde.")
          }
        } catch (e) {
          showError("Erreur réseau.")
        } finally {
          this.disabled = false
          this.innerHTML = '<i class="bi bi-save me-1"></i>Sauvegarder'
        }
      })
      return
    }

    let html = '<div class="card shadow-sm mb-3">'
    html += '<div class="card-header">Aperçu CV en temps réel</div>'
    html += '<div class="card-body">'

    // Progress bar
    html += `<div class="mb-3">
      <small class="text-muted">Complétion: ${percentage}%</small>
      <div class="progress" style="height: 5px;">
        <div class="progress-bar" role="progressbar" style="width: ${percentage}%"
             aria-valuenow="${percentage}" aria-valuemin="0" aria-valuemax="100"></div>
      </div>
    </div>`

    // CV Data preview
    if (cvData.prenom || cvData.nom) {
      html += `<p class="mb-1"><strong>${cvData.prenom || ""} ${cvData.nom || ""}</strong></p>`
    }
    if (cvData.titre_professionnel) {
      html += `<p class="mb-1 text-muted small">${cvData.titre_professionnel}</p>`
    }
    if (cvData.email) {
      html += `<p class="mb-1 small"><i class="bi bi-envelope me-1"></i>${cvData.email}</p>`
    }
    if (cvData.telephone) {
      html += `<p class="mb-0 small"><i class="bi bi-phone me-1"></i>${cvData.telephone}</p>`
    }

    html += "</div></div>"
    previewContainer.innerHTML = html
  }

  // Generate CV function
  async function generateCV() {
    const style = cvForm.querySelector('[name="style"]').value
    const language = cvForm.querySelector('[name="language"]').value
    const generateBtn = document.getElementById("generate-cv-btn")

    generateBtn.disabled = true
    generateBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Génération...'

    try {
      const response = await fetch("/api/generate-cv/", {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          "X-CSRFToken": getCookie("csrftoken"),
        },
        body: JSON.stringify({
          conversation_id: conversationId,
          style: style,
          language: language,
        }),
      })

      const data = await response.json()

      if (data.error) {
        showError(data.error)
      } else if (data.success) {
        const styleUsed = data.style
        showSuccess(`CV généré avec succès (Style: ${styleUsed})!`)
        // Trigger download
        setTimeout(() => {
          window.location.href = data.download_url
        }, 500)
      }
    } catch (error) {
      console.error("Error:", error)
      showError("Erreur lors de la génération du CV.")
    } finally {
      generateBtn.disabled = false
      generateBtn.innerHTML = '<i class="bi bi-download me-2"></i>Générer PDF'
    }
  }

  // Add message to chat
  function addMessage(role, content) {
    const messageDiv = document.createElement("div")
    messageDiv.className = `message message-${role}`

    const contentDiv = document.createElement("div")
    contentDiv.className = "message-content"
    contentDiv.innerHTML = formatMessage(content)

    const timeDiv = document.createElement("small")
    timeDiv.className = "text-muted"
    timeDiv.textContent = new Date().toLocaleTimeString("fr-FR", { hour: "2-digit", minute: "2-digit" })

    messageDiv.appendChild(contentDiv)
    messageDiv.appendChild(timeDiv)

    // Insert before typing indicator
    chatMessages.insertBefore(messageDiv, typingIndicator)
    scrollToBottom()
  }

  // Format message content
  function formatMessage(content) {
    // Convert line breaks to paragraphs
    return content
      .split("\n\n")
      .map((p) => `<p>${p.replace(/\n/g, "<br>")}</p>`)
      .join("")
  }

  // Scroll to bottom of chat
  function scrollToBottom() {
    chatMessages.scrollTop = chatMessages.scrollHeight
  }

  // Show error message
  function showError(message) {
    showAlert(message, "danger")
  }

  // Show success message
  function showSuccess(message) {
    showAlert(message, "success")
  }

  // Show info message
  function showInfo(message) {
    showAlert(message, "info")
  }

  // Show alert
  function showAlert(message, type) {
    const alertDiv = document.createElement("div")
    alertDiv.className = `alert alert-${type} alert-dismissible fade show position-fixed`
    alertDiv.style.cssText = "top: 80px; right: 20px; z-index: 1050; max-width: 350px;"
    alertDiv.innerHTML = `
            ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        `
    document.body.appendChild(alertDiv)

    // Auto remove after 5 seconds
    setTimeout(() => {
      alertDiv.remove()
    }, 5000)
  }

  // Get CSRF token
  function getCookie(name) {
    let cookieValue = null
    if (document.cookie && document.cookie !== "") {
      const cookies = document.cookie.split(";")
      for (let i = 0; i < cookies.length; i++) {
        const cookie = cookies[i].trim()
        if (cookie.substring(0, name.length + 1) === name + "=") {
          cookieValue = decodeURIComponent(cookie.substring(name.length + 1))
          break
        }
      }
    }
    return cookieValue
  }

  // Initial scroll to bottom
  scrollToBottom()

  updateCVPreview()
})
