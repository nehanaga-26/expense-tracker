/**
 * dashboard.js — Expense CRUD using the Fetch API
 *
 * Flow:
 *   1. Page loads → loadExpenses() calls GET /api/expenses
 *   2. User submits form → POST /api/expenses with JSON body
 *   3. Delete button → DELETE /api/expenses/:id
 *
 * Flask session cookie is sent automatically with each request
 * (browser includes cookies for same-origin requests).
 */

const expenseForm = document.getElementById("expenseForm");
const expenseList = document.getElementById("expenseList");
const emptyState = document.getElementById("emptyState");
const totalAmount = document.getElementById("totalAmount");
const expenseCount = document.getElementById("expenseCount");
const formMessage = document.getElementById("formMessage");

/** Format number as USD currency */
function formatMoney(amount) {
  return new Intl.NumberFormat("en-US", {
    style: "currency",
    currency: "USD",
  }).format(amount);
}

/** Format database timestamp for display (SQLite: "YYYY-MM-DD HH:MM:SS") */
function formatDate(dateStr) {
  const date = new Date(dateStr.replace(" ", "T"));
  return date.toLocaleDateString("en-US", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}

/** Show temporary message under the form */
function showMessage(text, type) {
  formMessage.textContent = text;
  formMessage.className = "form-message " + (type || "");
}

/** GET all expenses from the server */
async function loadExpenses() {
  try {
    const response = await fetch("/api/expenses");
    if (!response.ok) {
      if (response.status === 401 || response.redirected) {
        window.location.href = "/login";
        return;
      }
      throw new Error("Failed to load expenses");
    }

    const data = await response.json();
    renderExpenses(data.expenses);
    totalAmount.textContent = formatMoney(data.total);
    expenseCount.textContent = data.expenses.length;
  } catch (err) {
    console.error(err);
    showMessage("Could not load expenses. Please refresh.", "error");
  }
}

/** Build HTML list from expense array */
function renderExpenses(expenses) {
  // Remove old items (keep empty state template hidden when we have data)
  expenseList.querySelectorAll(".expense-item").forEach((el) => el.remove());

  if (expenses.length === 0) {
    emptyState.style.display = "block";
    return;
  }

  emptyState.style.display = "none";

  expenses.forEach(function (expense) {
    const li = document.createElement("li");
    li.className = "expense-item";
    li.dataset.id = expense.id;

    li.innerHTML =
      '<div class="expense-info">' +
      "<h3>" + escapeHtml(expense.title) + "</h3>" +
      '<p class="expense-meta">' +
      '<span class="category-pill">' + escapeHtml(expense.category) + "</span>" +
      formatDate(expense.created_at) +
      "</p>" +
      "</div>" +
      '<div class="expense-actions">' +
      '<span class="expense-amount">' + formatMoney(expense.amount) + "</span>" +
      '<button type="button" class="btn btn-danger delete-btn" data-id="' +
      expense.id +
      '">Delete</button>' +
      "</div>";

    expenseList.appendChild(li);
  });

  // Attach delete handlers
  document.querySelectorAll(".delete-btn").forEach(function (btn) {
    btn.addEventListener("click", handleDelete);
  });
}

/** Prevent XSS when inserting user-provided titles */
function escapeHtml(text) {
  const div = document.createElement("div");
  div.textContent = text;
  return div.innerHTML;
}

/** POST new expense */
async function handleSubmit(event) {
  event.preventDefault();
  showMessage("", "");

  const payload = {
    title: document.getElementById("title").value.trim(),
    amount: document.getElementById("amount").value,
    category: document.getElementById("category").value,
  };

  try {
    const response = await fetch("/api/expenses", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    const data = await response.json();

    if (!response.ok) {
      showMessage(data.error || "Could not add expense.", "error");
      return;
    }

    expenseForm.reset();
    showMessage("Expense added!", "success");
    await loadExpenses();
  } catch (err) {
    console.error(err);
    showMessage("Network error. Try again.", "error");
  }
}

/** DELETE expense by id */
async function handleDelete(event) {
  const id = event.target.dataset.id;
  if (!confirm("Delete this expense?")) return;

  try {
    const response = await fetch("/api/expenses/" + id, {
      method: "DELETE",
    });

    if (!response.ok) {
      const data = await response.json();
      showMessage(data.error || "Could not delete.", "error");
      return;
    }

    await loadExpenses();
    showMessage("Expense deleted.", "success");
  } catch (err) {
    console.error(err);
    showMessage("Network error. Try again.", "error");
  }
}

expenseForm.addEventListener("submit", handleSubmit);

// Load expenses when dashboard opens
loadExpenses();
