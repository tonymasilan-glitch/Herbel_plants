/**
 * Contact & Feedback Module — client-side validation + POST /api/feedback to SQLite.
 */

document.addEventListener("DOMContentLoaded", () => {
  if (document.body.dataset.page !== "contact") return;

  const form = document.getElementById("contactForm");
  const alertBox = document.getElementById("formAlert");
  const submitBtn = document.getElementById("submitFeedbackBtn");

  const emailPattern = /^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/;

  function clearErrors() {
    alertBox.innerHTML = "";
    ["user_name", "email", "subject", "message"].forEach((field) => {
      const el = document.getElementById(`error-${field}`);
      if (el) el.textContent = "";
    });
  }

  function showFieldErrors(errors) {
    Object.entries(errors || {}).forEach(([field, msg]) => {
      const el = document.getElementById(`error-${field}`);
      if (el) el.textContent = msg;
    });
  }

  function validateClientSide(payload) {
    const errors = {};
    if (!payload.user_name) errors.user_name = "Full name is required.";
    else if (payload.user_name.length < 2) errors.user_name = "Full name must be at least 2 characters.";

    if (!payload.email) errors.email = "Email address is required.";
    else if (!emailPattern.test(payload.email)) errors.email = "Please enter a valid email address.";

    if (!payload.subject) errors.subject = "Subject is required.";
    else if (payload.subject.length < 3) errors.subject = "Subject must be at least 3 characters.";

    if (!payload.message) errors.message = "Message is required.";
    else if (payload.message.length < 10) errors.message = "Message must be at least 10 characters.";
    else if (payload.message.length > 2000) errors.message = "Message must not exceed 2000 characters.";

    return errors;
  }

  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    clearErrors();

    const payload = {
      user_name: document.getElementById("userName").value.trim(),
      email: document.getElementById("userEmail").value.trim(),
      subject: document.getElementById("feedbackSubject").value.trim(),
      message: document.getElementById("feedbackMessage").value.trim(),
    };

    const clientErrors = validateClientSide(payload);
    if (Object.keys(clientErrors).length > 0) {
      showFieldErrors(clientErrors);
      alertBox.innerHTML = `<div class="alert alert-error">Please fix the errors highlighted below before submitting.</div>`;
      return;
    }

    submitBtn.disabled = true;
    submitBtn.textContent = "Submitting...";

    try {
      const data = await ArchiveUI.fetchJson("/api/feedback", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
      });

      alertBox.innerHTML = `
        <div class="alert alert-success">
          ${ArchiveUI.escapeHtml(data.message)}
          (Reference #${ArchiveUI.escapeHtml(data.feedback.feedback_id)})
        </div>
      `;
      form.reset();
    } catch (err) {
      if (err.details) showFieldErrors(err.details);
      alertBox.innerHTML = `<div class="alert alert-error">${ArchiveUI.escapeHtml(err.message)}</div>`;
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Submit Feedback";
    }
  });
});
