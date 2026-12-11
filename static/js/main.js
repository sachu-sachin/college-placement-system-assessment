document.addEventListener("DOMContentLoaded", () => {
    // Auto-dismiss alerts after 5 seconds
    document.querySelectorAll(".alert").forEach((el) => {
        setTimeout(() => {
            el.style.transition = "opacity 0.4s ease";
            el.style.opacity = "0";
            setTimeout(() => el.remove(), 400);
        }, 5000);
    });

    // Live search & eligibility filter on Job Drives page
    const driveSearch = document.getElementById("driveSearch");
    const eligibilityFilter = document.getElementById("eligibility-filter");
    const driveCards = document.querySelectorAll(".drive-card");

    function filterDrives() {
        const query = (driveSearch?.value || "").toLowerCase().trim();
        const elig = eligibilityFilter?.value || "all";

        driveCards.forEach((card) => {
            const text = card.dataset.search || "";
            const isEligible = card.dataset.eligible === "true";

            const matchesQuery = !query || text.includes(query);
            const matchesElig =
                elig === "all" ||
                (elig === "eligible" && isEligible) ||
                (elig === "ineligible" && !isEligible);

            card.style.display = matchesQuery && matchesElig ? "" : "none";
        });
    }

    if (driveSearch) driveSearch.addEventListener("input", filterDrives);
    if (eligibilityFilter) eligibilityFilter.addEventListener("change", filterDrives);

    // Client-side PDF check on resume upload
    const resumeInput = document.querySelector('input[type="file"][name="resume"]');
    if (resumeInput) {
        resumeInput.addEventListener("change", () => {
            const file = resumeInput.files[0];
            if (!file) return;
            if (!file.name.toLowerCase().endsWith(".pdf")) {
                alert("Only PDF files are allowed for resumes.");
                resumeInput.value = "";
                return;
            }
            if (file.size > 5 * 1024 * 1024) {
                alert("Resume must be smaller than 5 MB.");
                resumeInput.value = "";
            }
        });
    }
});
