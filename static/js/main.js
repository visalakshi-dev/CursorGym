document.documentElement.classList.add("js");

const fallbackImage = (img) => {
  img.classList.add("is-broken");
  img.removeAttribute("src");
};

document.querySelectorAll("img").forEach((img) => {
  img.addEventListener("error", () => fallbackImage(img));
  if (img.complete && img.naturalWidth === 0) fallbackImage(img);
});

const nav = document.querySelector(".nav");
const toggle = document.querySelector(".menu-toggle");
const links = document.querySelectorAll(".nav-links a");

toggle?.addEventListener("click", () => {
  const open = nav.classList.toggle("is-open");
  toggle.setAttribute("aria-expanded", String(open));
});

links.forEach((link) =>
  link.addEventListener("click", () => {
    nav.classList.remove("is-open");
    toggle?.setAttribute("aria-expanded", "false");
  })
);

window.addEventListener("scroll", () => {
  nav.classList.toggle("is-scrolled", window.scrollY > 12);
});

const sections = [...document.querySelectorAll("section[id]")];
const setActive = () => {
  const y = window.scrollY + 120;
  let current = sections[0]?.id;
  sections.forEach((section) => {
    if (section.offsetTop <= y) current = section.id;
  });
  links.forEach((link) => {
    link.classList.toggle("is-active", link.getAttribute("href") === `#${current}`);
  });
};
window.addEventListener("scroll", setActive);
setActive();

const dayTabs = document.querySelectorAll(".day-tab");
const rows = document.querySelectorAll(".class-row");
dayTabs.forEach((tab) => {
  tab.addEventListener("click", () => {
    dayTabs.forEach((t) => t.classList.remove("is-on"));
    tab.classList.add("is-on");
    const day = tab.dataset.day;
    rows.forEach((row) => {
      row.classList.toggle("is-hidden", day !== "all" && row.dataset.day !== day);
    });
  });
});

const tiltCards = document.querySelectorAll("[data-tilt]");
tiltCards.forEach((card) => {
  card.addEventListener("mousemove", (event) => {
    const rect = card.getBoundingClientRect();
    const x = (event.clientX - rect.left) / rect.width;
    const y = (event.clientY - rect.top) / rect.height;
    const rx = (0.5 - y) * 10;
    const ry = (x - 0.5) * 12;
    card.style.transform = `perspective(900px) rotateX(${rx}deg) rotateY(${ry}deg)`;
  });
  card.addEventListener("mouseleave", () => {
    card.style.transform = "perspective(900px) rotateX(0) rotateY(0)";
  });
});

const form = document.querySelector("#join-form");
const statusEl = document.querySelector("#form-status");

const showFieldError = (name, message) => {
  const el = document.querySelector(`[data-error-for="${name}"]`);
  if (el) el.textContent = message || "";
};

const clientValidate = (data) => {
  const errors = {};
  if (!data.name || data.name.trim().length < 2) errors.name = "Enter your full name.";
  if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email || "")) errors.email = "Enter a valid email.";
  if (!/^[+\d(][\d\s().-]{6,}$/.test(data.phone || "")) errors.phone = "Enter a reachable phone number.";
  if (!data.goal) errors.goal = "Choose a training goal.";
  if (!data.plan) errors.plan = "Choose a membership interest.";
  if (!data.message || data.message.trim().length < 12) {
    errors.message = "Tell us a bit more (at least 12 characters).";
  }
  return errors;
};

form?.addEventListener("submit", async (event) => {
  event.preventDefault();
  ["name", "email", "phone", "goal", "plan", "message"].forEach((name) => showFieldError(name, ""));
  statusEl.className = "form-status";
  statusEl.textContent = "";

  const data = Object.fromEntries(new FormData(form).entries());
  const errors = clientValidate(data);
  if (Object.keys(errors).length) {
    Object.entries(errors).forEach(([name, message]) => showFieldError(name, message));
    statusEl.classList.add("error");
    statusEl.textContent = "Fix the highlighted fields and try again.";
    return;
  }

  const button = form.querySelector("button[type='submit']");
  button.disabled = true;
  button.textContent = "Sending...";

  try {
    const response = await fetch("/api/inquire", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(data),
    });
    const payload = await response.json();
    if (!response.ok) {
      statusEl.classList.add("error");
      statusEl.textContent = (payload.errors || ["Something went wrong."]).join(" ");
    } else {
      statusEl.classList.add("ok");
      statusEl.textContent = payload.message;
      form.reset();
    }
  } catch {
    statusEl.classList.add("error");
    statusEl.textContent = "Network issue — please try again in a moment.";
  } finally {
    button.disabled = false;
    button.textContent = "Request a walkthrough";
  }
});

const bootMotion = () => {
  if (!window.gsap || window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    document.querySelectorAll(".reveal").forEach((el) => {
      el.style.opacity = "1";
      el.style.transform = "none";
    });
    return;
  }

  gsap.registerPlugin(ScrollTrigger);

  gsap.to(".hero-bg img", {
    yPercent: 18,
    ease: "none",
    scrollTrigger: { trigger: ".hero", start: "top top", end: "bottom top", scrub: true },
  });

  gsap.utils.toArray(".reveal").forEach((el) => {
    gsap.fromTo(
      el,
      { opacity: 0, y: 40 },
      {
        opacity: 1,
        y: 0,
        duration: 0.9,
        ease: "power3.out",
        scrollTrigger: { trigger: el, start: "top 84%" },
      }
    );
  });

  document.querySelectorAll("[data-count]").forEach((el) => {
    const target = Number(el.dataset.count);
    const obj = { n: 0 };
    ScrollTrigger.create({
      trigger: el,
      start: "top 85%",
      once: true,
      onEnter: () => {
        gsap.to(obj, {
          n: target,
          duration: 1.6,
          ease: "power2.out",
          onUpdate: () => {
            el.textContent = Math.floor(obj.n).toLocaleString();
          },
        });
      },
    });
  });
};

bootMotion();
