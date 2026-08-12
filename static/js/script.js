// =========================================================
// NAV: scroll state + mobile toggle
// =========================================================
const nav = document.getElementById("nav");
const navToggle = document.getElementById("navToggle");
const navLinks = document.getElementById("navLinks");

window.addEventListener("scroll", () => {
  nav.classList.toggle("scrolled", window.scrollY > 20);
});

navToggle.addEventListener("click", () => {
  const open = navLinks.classList.toggle("open");
  navToggle.classList.toggle("open", open);
  navToggle.setAttribute("aria-expanded", open);
});

navLinks.querySelectorAll("a").forEach((link) => {
  link.addEventListener("click", () => {
    navLinks.classList.remove("open");
    navToggle.classList.remove("open");
  });
});

// =========================================================
// TERMINAL TYPING ANIMATION
// =========================================================
(function typeTerminal() {
  const el = document.getElementById("typeOut");
  const text =
    "Maheshkumar K\nAspiring Full Stack Developer\nBuilding with Flask, JS & SQL";
  let i = 0;

  function tick() {
    if (i <= text.length) {
      el.textContent = text.slice(0, i);
      i++;
      setTimeout(tick, 28);
    }
  }
  setTimeout(tick, 900);
})();

// =========================================================
// SCROLL REVEAL
// =========================================================
const revealTargets = document.querySelectorAll(
  ".about-grid, .skills-columns, .project-grid, .contact-grid"
);
revealTargets.forEach((el) => el.classList.add("reveal"));

const io = new IntersectionObserver(
  (entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.classList.add("in-view");
        io.unobserve(entry.target);
      }
    });
  },
  { threshold: 0.15 }
);
revealTargets.forEach((el) => io.observe(el));

// =========================================================
// PROJECTS: fetch, render cards, modal detail view
// =========================================================
const projectGrid = document.getElementById("projectGrid");
const modalOverlay = document.getElementById("modalOverlay");
const modalClose = document.getElementById("modalClose");

let projectsData = [];

async function loadProjects() {
  try {
    const res = await fetch("/api/projects");
    projectsData = await res.json();
    renderProjectCards(projectsData);
  } catch (err) {
    projectGrid.innerHTML =
      '<p style="color:var(--text-muted)">Could not load projects right now.</p>';
    console.error(err);
  }
}

function renderProjectCards(projects) {
  projectGrid.innerHTML = projects
    .map(
      (p, idx) => `
    <article class="project-card glass" data-slug="${p.slug}" tabindex="0" role="button" aria-label="View details for ${p.title}">
      <div class="project-card-top">
        <span class="project-index">0${idx + 1}</span>
        <span class="project-arrow">→</span>
      </div>
      <h3 class="project-title">${p.title}</h3>
      <p class="project-desc">${p.card_summary}</p>
      <div class="project-tech">
        ${p.tech_stack.map((t) => `<span>${t}</span>`).join("")}
      </div>
    </article>
  `
    )
    .join("");

  document.querySelectorAll(".project-card").forEach((card) => {
    card.addEventListener("click", () => openModal(card.dataset.slug));
    card.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        openModal(card.dataset.slug);
      }
    });
  });
}

function openModal(slug) {
  const p = projectsData.find((proj) => proj.slug === slug);
  if (!p) return;

  document.getElementById("modalTitle").textContent = p.title;
  document.getElementById("modalDesc").textContent = p.description;

  // Technology used — detailed list with a short description per tool.
  document.getElementById("modalTechDetails").innerHTML = p.tech_details
    .map(
      (t) => `<li><span class="tech-name">${t.name}</span><span class="tech-desc">${t.desc}</span></li>`
    )
    .join("");

  // Modules used — only shown when the project has modules defined.
  const modulesBlock = document.getElementById("modalModulesBlock");
  if (p.modules && p.modules.length > 0) {
    modulesBlock.style.display = "";
    document.getElementById("modalInstitution").textContent = p.institution || "";
    document.getElementById("modalInstitution").style.display = p.institution ? "" : "none";
    document.getElementById("modalModules").innerHTML = p.modules
      .map((m) => `<li>${m}</li>`)
      .join("");
  } else {
    modulesBlock.style.display = "none";
  }

  // Certificate button — only shown when a certificate link is provided.
  const certBtn = document.getElementById("modalCertBtn");
  if (p.certificate_url) {
    certBtn.href = p.certificate_url;
    certBtn.style.display = "";
  } else {
    certBtn.style.display = "none";
  }

  // Output screenshot(s) — always the final section. Falls back to a
  // clearly marked placeholder until real images are provided.
  const shotEl = document.getElementById("modalScreenshot");
  if (p.screenshots && p.screenshots.length > 0) {
    shotEl.classList.add("has-images");
    shotEl.innerHTML = p.screenshots
      .map(
        (src) => `
      <div class="screenshot-item">
        <img src="${src}" alt="${p.title} output screenshot" loading="lazy" />
      </div>`
      )
      .join("");
  } else {
    shotEl.classList.remove("has-images");
    shotEl.innerHTML = `
      <div class="screenshot-placeholder">
        <div class="ph-icon">▢</div>
        <div>Output screenshot — to be added</div>
      </div>`;
  }

  modalOverlay.classList.add("open");
  document.body.style.overflow = "hidden";
}

function closeModal() {
  modalOverlay.classList.remove("open");
  document.body.style.overflow = "";
}

modalClose.addEventListener("click", closeModal);
modalOverlay.addEventListener("click", (e) => {
  if (e.target === modalOverlay) closeModal();
});
document.addEventListener("keydown", (e) => {
  if (e.key === "Escape") closeModal();
});

loadProjects();

// =========================================================
// CONTACT FORM
// =========================================================
const contactForm = document.getElementById("contactForm");
const cfStatus = document.getElementById("cf-status");
const cfSubmit = document.getElementById("cf-submit");

contactForm.addEventListener("submit", async (e) => {
  e.preventDefault();

  const payload = {
    name: document.getElementById("cf-name").value.trim(),
    email: document.getElementById("cf-email").value.trim(),
    message: document.getElementById("cf-message").value.trim(),
  };

  cfStatus.textContent = "";
  cfStatus.className = "form-status";
  cfSubmit.disabled = true;
  cfSubmit.textContent = "Sending…";

  try {
    const res = await fetch("/api/contact", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    if (res.ok && data.ok) {
      cfStatus.textContent = "✓ " + data.message;
      cfStatus.classList.add("success");
      contactForm.reset();
    } else {
      cfStatus.textContent = data.error || "Something went wrong. Please try again.";
      cfStatus.classList.add("error");
    }
  } catch (err) {
    cfStatus.textContent = "Network error — please try again.";
    cfStatus.classList.add("error");
  } finally {
    cfSubmit.disabled = false;
    cfSubmit.textContent = "Send Message";
  }
});
