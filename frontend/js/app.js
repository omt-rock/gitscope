// GitScope - Frontend Logic

// Backend API URL
const API_BASE_URL = "https://gitscope-api-6jrr.onrender.com";
const usernameInput = document.getElementById("usernameInput");
const searchButton = document.getElementById("searchButton");

const loading = document.getElementById("loading");
const errorMessage = document.getElementById("errorMessage");

const repositoryContainer = document.getElementById("repositoryContainer");
const repoSearch = document.getElementById("repoSearch");

const repoSort = document.getElementById("repoSort");
const languageFilter = document.getElementById("languageFilter");

const starsFilter = document.getElementById("starsFilter");
const activeFilters = document.getElementById("activeFilters");

const clearFilters = document.getElementById("clearFilters");
const exportJsonButton = document.getElementById("exportJsonButton");

const exportXmlButton = document.getElementById("exportXmlButton");

const searchButtonText = searchButton.textContent;

function setLoading(isLoading) {
    if (isLoading) {
        loading.classList.remove("hidden");
        searchButton.disabled = true;
        searchButton.textContent = "Searching...";
    } else {
        loading.classList.add("hidden");
        searchButton.disabled = false;
        searchButton.textContent = searchButtonText;
    }
}

// Store repositories so we can search them locally
let allRepositories = [];

let currentPage = 1;
const repositoriesPerPage = 6;

// Fetch repositories from our FastAPI backend
async function fetchRepositories(username) {
    const response = await fetch(
        `${API_BASE_URL}/api/repositories/${encodeURIComponent(username)}`
    );

    const result = await response.json();

    if (response.status === 404) {
        throw new Error("GitHub username not found.");
    }

    if (response.status === 403 || response.status === 429) {
        throw new Error("GitHub API rate limit reached. Try again later.");
    }

    if (response.status === 422) {
        throw new Error("Invalid GitHub username. Use only letters, numbers, and hyphens.");
    }

    if (!response.ok || !result.success) {
        const message = typeof result.detail === "string"
            ? result.detail
            : "Unable to fetch repositories.";

        throw new Error(message);
    }

    return result.data;
}

function displayProfile(profile) {
    document.getElementById("avatar").src = profile.avatar_url;

    document.getElementById("avatar").alt =
        `${profile.login}'s avatar`;

    document.getElementById("profileName").textContent =
        profile.name || profile.login;

    document.getElementById("username").textContent =
        `@${profile.login}`;

    document.getElementById("bio").textContent =
        profile.bio || "No bio available.";

    document.getElementById("githubProfileLink").href =
        profile.html_url;

    document.getElementById("followers").textContent =
        profile.followers.toLocaleString();

    document.getElementById("following").textContent =
        profile.following.toLocaleString();

    document.getElementById("publicRepos").textContent =
        profile.public_repos.toLocaleString();

    document.getElementById("profileSection").classList.remove("hidden");
}

// Fetch GitHub profile information
async function fetchProfile(username) {
    const response = await fetch(
        `${API_BASE_URL}/api/profile/${encodeURIComponent(username)}`
    );

    const result = await response.json();

    if (response.status === 404) {
        throw new Error("GitHub username not found.");
    }

    if (response.status === 403 || response.status === 429) {
        throw new Error("GitHub API rate limit reached. Try again later.");
    }

    if (response.status === 422) {
        throw new Error("Invalid GitHub username. Use only letters, numbers, and hyphens.");
    }

    if (!response.ok || !result.success) {
        const message = typeof result.detail === "string"
            ? result.detail
            : "Unable to fetch profile.";

        throw new Error(message);
    }

    return result.data;
}

// Display repository cards
function displayRepositories(repositories) {
    repositoryContainer.innerHTML = "";

    if (!repositories || repositories.length === 0) {
        const emptyMessage = document.createElement("div");
        emptyMessage.className = "empty-repositories";
        emptyMessage.textContent =
            "No repositories found. Try changing your search or filters.";

        repositoryContainer.appendChild(emptyMessage);
        updatePagination(0);
        return;
    }

    // Calculate pagination
    const startIndex = (currentPage - 1) * repositoriesPerPage;
    const endIndex = startIndex + repositoriesPerPage;

    const currentRepositories = repositories.slice(startIndex, endIndex);

    currentRepositories.forEach(repo => {
        const card = document.createElement("div");
        card.className = "repo-card";

        // Repository Header
        const header = document.createElement("div");
        header.className = "repo-card-header";

        const title = document.createElement("h3");
        const link = document.createElement("a");

        link.href = repo.html_url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = repo.name;

        title.appendChild(link);

        const repoIcon = document.createElement("span");
        repoIcon.className = "repo-icon";
        repoIcon.textContent = "◇";

        header.append(repoIcon, title);

        // Repository Visibility
        const visibility = document.createElement("span");
        visibility.className = "repo-visibility";
        visibility.textContent =
            repo.visibility || (repo.private ? "Private" : "Public");

        header.appendChild(visibility);

        // Repository Description
        const description = document.createElement("p");
        description.className = "repo-description";
        description.textContent =
            repo.description || "No description available.";

        // Repository Topics
        const topicsContainer = document.createElement("div");
        topicsContainer.className = "repo-topics";

        if (Array.isArray(repo.topics)) {
            repo.topics.slice(0, 4).forEach(topic => {
                const topicTag = document.createElement("span");
                topicTag.className = "repo-topic";
                topicTag.textContent = topic;

                topicsContainer.appendChild(topicTag);
            });
        }

        // Repository Footer
        const footer = document.createElement("div");
        footer.className = "repo-card-footer";

        const language = document.createElement("span");
        language.className = "repo-language";

        const languageDot = document.createElement("span");
        languageDot.className = "language-dot";

        const languageName = document.createElement("span");
        languageName.textContent = repo.language || "Not specified";

        language.append(languageDot, languageName);

        const meta = document.createElement("div");
        meta.className = "repo-meta";

        const stars = document.createElement("span");
        stars.textContent =
            `★ ${repo.stars ?? repo.stargazers_count ?? 0}`;

        const forks = document.createElement("span");
        forks.textContent =
            `⑂ ${repo.forks ?? repo.forks_count ?? 0}`;

        meta.append(stars, forks);

        footer.append(language, meta);

        // Repository Additional Information
        const details = document.createElement("div");
        details.className = "repo-details";

        const branch = document.createElement("span");
        branch.textContent = `⑂ ${repo.default_branch || "Unknown branch"}`;

        const updated = document.createElement("span");
        const updatedDate = repo.updated_at
            ? new Date(repo.updated_at).toLocaleDateString("en-IN", {
                day: "numeric",
                month: "short",
                year: "numeric"
            })
            : "Unknown";

        updated.textContent = `Updated ${updatedDate}`;

        details.append(branch, updated);

        // Open Repository Button
        const actions = document.createElement("div");
        actions.className = "repo-card-actions";

        const openButton = document.createElement("a");
        openButton.className = "repo-open-button";
        openButton.href = repo.html_url;
        openButton.target = "_blank";
        openButton.rel = "noopener noreferrer";
        openButton.textContent = "View Repository ↗";

        actions.appendChild(openButton);

        // Assemble Card
        card.append(
            header,
            description,
            topicsContainer,
            footer,
            details,
            actions
        );

        repositoryContainer.appendChild(card);
    });

    updatePagination(repositories.length);
}

function updatePagination(totalRepositories) {
    const totalPages = Math.ceil(totalRepositories / repositoriesPerPage);

    const prevButton = document.getElementById("prevPage");
    const nextButton = document.getElementById("nextPage");
    const pageInfo = document.getElementById("pageInfo");
    const pagination = document.getElementById("pagination");

    if (totalPages <= 1) {
        pagination.classList.add("hidden");
        return;
    }

    pagination.classList.remove("hidden");

    pageInfo.textContent = `Page ${currentPage} of ${totalPages}`;

    prevButton.disabled = currentPage === 1;
    nextButton.disabled = currentPage === totalPages;
}

async function loadDashboard(username) {
    try {
        // Start loading
        setLoading(true);

        exportXmlButton.disabled = true;
        exportJsonButton.disabled = true;

        errorMessage.classList.add("hidden");
        // Hide welcome card when a search begins
        document.querySelector(".welcome-card").classList.add("hidden");

        const profileSection = document.getElementById("profileSection");
        const statsSection = document.getElementById("statsSection");
        const analyticsSection = document.getElementById("analytics");
        const activitySection = document.getElementById("recentActivity");
        const repositoriesSection = document.getElementById("repositories");
        const emptyDashboardState = document.getElementById("emptyDashboardState");

        // Hide previous dashboard content
        profileSection.classList.add("hidden");
        statsSection.classList.add("hidden");
        analyticsSection.classList.add("hidden");
        activitySection.classList.add("hidden");
        repositoriesSection.classList.add("hidden");
        emptyDashboardState.classList.add("hidden");

        // Clear previous repositories
        repositoryContainer.innerHTML = "";
        repoSearch.value = "";
        allRepositories = [];

        // Reset pagination
        currentPage = 1;

        document.getElementById("pagination").classList.add("hidden");
        document.getElementById("pageInfo").textContent = "Page 1";

        // Reset filters
        languageFilter.value = "all";
        starsFilter.value = "all";
        repoSort.value = "stars";

        document.getElementById("activeFilters").innerHTML = "";

        // Close filter panel
        filterPanel.classList.add("hidden");
        filterToggle.classList.remove("active");
        filterToggle.setAttribute("aria-expanded", "false");

        // Clear previous analytics
        document.getElementById("totalRepos").textContent = "0";
        document.getElementById("totalStars").textContent = "0";
        document.getElementById("totalForks").textContent = "0";

        document.getElementById("languageStats").innerHTML = "";
        document.getElementById("recentActivityContainer").innerHTML = "";

        // Destroy previous chart
        if (languageChart) {
            languageChart.destroy();
            languageChart = null;
        }

        // Fetch profile and repositories simultaneously
        const [profile, repositories] = await Promise.all([
            fetchProfile(username),
            fetchRepositories(username)
        ]);

        // Display profile
        displayProfile(profile);
        profileSection.classList.remove("hidden");

        // Store repositories
        allRepositories = repositories;

        // Check whether repositories exist
        if (repositories.length === 0) {
            emptyDashboardState.classList.remove("hidden");

        } else {
            // Populate dashboard insights
            populateLanguageFilter();
            displayRecentActivity(repositories);
            sortRepositories();
            calculateAnalytics(allRepositories);

            // Show dashboard sections
            statsSection.classList.remove("hidden");
            analyticsSection.classList.remove("hidden");
            activitySection.classList.remove("hidden");
            repositoriesSection.classList.remove("hidden");
        }

        // Enable exports after successful loading
        exportJsonButton.disabled = false;
        exportXmlButton.disabled = false;

    } catch (error) {
        errorMessage.textContent = error.message;
        errorMessage.classList.remove("hidden");

    } finally {
        setLoading(false);
    }
}

searchButton.addEventListener("click", () => {
    const username = usernameInput.value.trim();

    if (!username) {
        errorMessage.textContent = "Please enter a GitHub username.";
        errorMessage.classList.remove("hidden");
        return;
    }

    loadDashboard(username);
});


// Search when Enter is pressed
usernameInput.addEventListener("keydown", (event) => {
    if (event.key === "Enter" && !searchButton.disabled) {
        searchButton.click();
    }
});


// Filter repositories
repoSearch.addEventListener("input", () => {
    sortRepositories();
});

repoSort.addEventListener("change", () => {
    sortRepositories();
});

document.getElementById("prevPage").addEventListener("click", () => {
    if (currentPage > 1) {
        currentPage--;
        sortRepositories(false);
    }
});

document.getElementById("nextPage").addEventListener("click", () => {
    const searchTerm = repoSearch.value.toLowerCase();

    const filteredRepositories = allRepositories.filter(repo =>
        repo.name.toLowerCase().includes(searchTerm)
    );

    const totalPages = Math.ceil(
        filteredRepositories.length / repositoriesPerPage
    );

    if (currentPage < totalPages) {
        currentPage++;
        sortRepositories(false);
    }
});

function calculateAnalytics(repositories) {
    const totalRepos = repositories.length;

    const totalStars = repositories.reduce(
    (sum, repo) => sum + (repo.stargazers_count ?? repo.stars ?? 0),
    0
);

const totalForks = repositories.reduce(
    (sum, repo) => sum + (repo.forks_count ?? repo.forks ?? 0),
    0
);

    const languageCounts = {};

    repositories.forEach(repo => {
        if (repo.language) {
            languageCounts[repo.language] =
                (languageCounts[repo.language] || 0) + 1;
        }
    });

    document.getElementById("totalRepos").textContent =
        totalRepos.toLocaleString();

    document.getElementById("totalStars").textContent =
        totalStars.toLocaleString();

    document.getElementById("totalForks").textContent =
        totalForks.toLocaleString();

    displayLanguageChart(languageCounts);
    displayLanguageStats(languageCounts);
}

let languageChart = null;

// Display Top Programming Languages
function displayLanguageStats(languageCounts) {
    const container = document.getElementById("languageStats");

    container.innerHTML = "";

    const entries = Object.entries(languageCounts)
        .sort((a, b) => b[1] - a[1]);

    const totalRepos = allRepositories.length;

    const detectedRepos = entries.reduce(
        (sum, [, count]) => sum + count,
        0
    );

    // Handle profiles without language data
    if (detectedRepos === 0) {
        const emptyMessage = document.createElement("div");
        emptyMessage.className = "language-empty";

        emptyMessage.textContent = totalRepos === 0
            ? "No repositories available to analyze yet."
            : "Language information isn't available for this profile's repositories yet.";

        container.appendChild(emptyMessage);
        return;
    }

    // Include repositories without detected languages
    const unknownRepos = totalRepos - detectedRepos;

    if (unknownRepos > 0) {
        entries.push(["Not detected", unknownRepos]);
    }

    const colors = [
        "#3572A5",
        "#f1e05a",
        "#e34c26",
        "#563d7c",
        "#2b7489",
        "#4F5D95",
        "#89e051",
        "#00ADD8",
        "#f34b7d",
        "#8b949e"
    ];

    entries.forEach(([language, count], index) => {
        const percentage = totalRepos > 0
            ? (count / totalRepos) * 100
            : 0;

        const stat = document.createElement("div");
        stat.className = "language-stat";

        const header = document.createElement("div");
        header.className = "language-stat-header";

        const name = document.createElement("span");
        name.className = "language-stat-name";
        name.textContent = language;

        const countText = document.createElement("span");
        countText.className = "language-stat-count";
        countText.textContent =
            `${count} repos · ${percentage.toFixed(1)}%`;

        header.append(name, countText);

        const progress = document.createElement("div");
        progress.className = "language-progress";

        const bar = document.createElement("div");
        bar.className = "language-progress-bar";

        bar.style.width = `${percentage}%`;

        bar.style.backgroundColor =
            language === "Not detected"
                ? "#8b949e"
                : colors[index % colors.length];

        progress.appendChild(bar);
        stat.append(header, progress);

        container.appendChild(stat);
    });
}

// Display Recently Updated Repositories
function displayRecentActivity(repositories) {
    const container = document.getElementById("recentActivityContainer");

    container.innerHTML = "";

    if (!repositories || repositories.length === 0) {
        const emptyMessage = document.createElement("div");
        emptyMessage.className = "activity-empty";
        emptyMessage.textContent = "No recent activity available.";

        container.appendChild(emptyMessage);
        return;
    }

    // Sort repositories by latest update
    const recentRepositories = [...repositories]
        .sort((a, b) => new Date(b.updated_at) - new Date(a.updated_at))
        .slice(0, 5);

    recentRepositories.forEach(repo => {
        const item = document.createElement("div");
        item.className = "activity-item";

        // Repository information
        const info = document.createElement("div");
        info.className = "activity-info";

        const title = document.createElement("h3");
        const link = document.createElement("a");

        link.href = repo.html_url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = repo.name;

        title.appendChild(link);

        // Repository metadata
        const meta = document.createElement("div");
        meta.className = "activity-meta";

        const language = document.createElement("span");
        language.textContent = repo.language || "Unknown language";

        const stars = document.createElement("span");
        stars.textContent = `★ ${repo.stars ?? repo.stargazers_count ?? 0}`;

        const forks = document.createElement("span");
        forks.textContent = `⑂ ${repo.forks ?? repo.forks_count ?? 0}`;

        meta.append(language, stars, forks);
        info.append(title, meta);

        // Last updated date
        const date = document.createElement("span");
        date.className = "activity-date";

        const updatedDate = new Date(repo.updated_at);

        date.textContent = `Updated ${updatedDate.toLocaleDateString(
            "en-IN",
            {
                day: "numeric",
                month: "short",
                year: "numeric"
            }
        )}`;

        item.append(info, date);
        container.appendChild(item);
    });
}

function displayLanguageChart(languageCounts) {
    const canvas = document.getElementById("languageChart");
    const emptyState = document.getElementById("languageChartEmpty");

    const labels = Object.keys(languageCounts);
    const values = Object.values(languageCounts);

    // Destroy previous chart
    if (languageChart) {
        languageChart.destroy();
        languageChart = null;
    }

    // Handle empty language data
    if (labels.length === 0) {
        canvas.classList.add("hidden");
        emptyState.classList.remove("hidden");
        return;
    }

    // Show chart and hide empty state
    canvas.classList.remove("hidden");
    emptyState.classList.add("hidden");

    const languageColors = [
        "#3572A5",
        "#f1e05a",
        "#e34c26",
        "#563d7c",
        "#2b7489",
        "#4F5D95",
        "#89e051",
        "#00ADD8",
        "#f34b7d",
        "#dea584"
    ];

    const centerTextPlugin = {
        id: "centerText",

        beforeDraw(chart) {
            const { ctx, chartArea } = chart;

            if (!chartArea) return;

            const centerX = (chartArea.left + chartArea.right) / 2;
            const centerY = (chartArea.top + chartArea.bottom) / 2;

            const total = document.getElementById("totalRepos").textContent;

            ctx.save();

            ctx.font = "bold 28px Arial";
            ctx.fillStyle = "#f0f6fc";
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";

            ctx.fillText(total, centerX, centerY - 9);

            ctx.font = "12px Arial";
            ctx.fillStyle = "#8b949e";

            ctx.fillText("Repositories", centerX, centerY + 17);

            ctx.restore();
        }
    };

    languageChart = new Chart(canvas, {
        type: "doughnut",

        data: {
            labels: labels,

            datasets: [{
                data: values,
                backgroundColor: labels.map(
                    (_, index) => languageColors[index % languageColors.length]
                ),
                borderColor: "#161b22",
                borderWidth: 3,
                hoverOffset: 10,
                borderRadius: 5,
                spacing: 3
            }]
        },

        plugins: [centerTextPlugin],

        options: {
            responsive: true,
            maintainAspectRatio: false,
            cutout: "68%",

            animation: {
                animateRotate: true,
                animateScale: true,
                duration: 900
            },

            interaction: {
                intersect: true,
                mode: "nearest"
            },

            plugins: {
                legend: {
                    position: "bottom",

                    labels: {
                        color: "#f0f6fc",
                        padding: 20,
                        usePointStyle: true,
                        pointStyle: "circle",
                        boxWidth: 9,
                        font: {
                            size: 12,
                            weight: "500"
                        }
                    }
                },

                tooltip: {
                    backgroundColor: "#1c2128",
                    titleColor: "#f0f6fc",
                    bodyColor: "#c9d1d9",
                    borderColor: "#30363d",
                    borderWidth: 1,
                    padding: 12,
                    cornerRadius: 8,

                    callbacks: {
                        label: function(context) {
                            const total = context.dataset.data.reduce(
                                (sum, value) => sum + value, 0
                            );

                            const value = context.raw;
                            const percentage = ((value / total) * 100).toFixed(1);

                            return ` ${value} repositories (${percentage}%)`;
                        }
                    }
                }
            }
        }
    });
}

function populateLanguageFilter() {
    const languages = [
        ...new Set(
            allRepositories
                .map(repo => repo.language)
                .filter(language => language)
        )
    ];

    languages.sort();

    languageFilter.innerHTML = '<option value="all">All Languages</option>';

    languages.forEach(language => {
        const option = document.createElement("option");
        option.value = language;
        option.textContent = language;

        languageFilter.appendChild(option);
    });
}

function sortRepositories(resetPage = true) {
    const sortType = repoSort.value;

    let sortedRepositories = [...allRepositories];

    // Sorting
    if (sortType === "stars") {
        sortedRepositories.sort(
            (a, b) =>
                (b.stars ?? b.stargazers_count ?? 0) -
                (a.stars ?? a.stargazers_count ?? 0)
        );
    }
    else if (sortType === "updated") {
        sortedRepositories.sort(
            (a, b) => new Date(b.updated_at) - new Date(a.updated_at)
        );
    }
    else if (sortType === "name") {
        sortedRepositories.sort((a, b) =>
            a.name.localeCompare(b.name)
        );
    }

    // Search and filters
    const searchTerm = repoSearch.value.toLowerCase();
    const selectedLanguage = languageFilter.value;
    const minimumStars = starsFilter.value;

    sortedRepositories = sortedRepositories.filter(repo => {

        const matchesName = repo.name.toLowerCase().includes(searchTerm);

        const matchesLanguage =
            selectedLanguage === "all" ||
            repo.language === selectedLanguage;

        const repoStars = repo.stars ?? repo.stargazers_count ?? 0;

        const matchesStars =
            minimumStars === "all" ||
            repoStars >= Number(minimumStars);

        return matchesName && matchesLanguage && matchesStars;
    });

    // Reset pagination when filters change
    if (resetPage) {
        currentPage = 1;
    }

    // Update active filter indicators
    displayActiveFilters();

    // Display repositories
    displayRepositories(sortedRepositories);
}

function displayActiveFilters() {

    activeFilters.innerHTML = "";

    const selectedLanguage = languageFilter.value;
    const minimumStars = starsFilter.value;

    if (selectedLanguage !== "all") {
        const languageTag = document.createElement("span");

        languageTag.className = "active-filter-tag";
        languageTag.textContent = `Language: ${selectedLanguage}`;

        activeFilters.appendChild(languageTag);
    }

    if (minimumStars !== "all") {
        const starsTag = document.createElement("span");

        starsTag.className = "active-filter-tag";
        starsTag.textContent = `${minimumStars}+ Stars`;

        activeFilters.appendChild(starsTag);
    }
}

languageFilter.addEventListener("change", () => {
    currentPage = 1;
    sortRepositories();
});

// Minimum stars filter
starsFilter.addEventListener("change", () => {
    sortRepositories();
});

// Clear all filters
clearFilters.addEventListener("click", () => {

    languageFilter.value = "all";
    starsFilter.value = "all";

    repoSearch.value = "";

    currentPage = 1;

    sortRepositories();
});

// Toggle repository filter panel

const filterToggle = document.getElementById("filterToggle");
const filterPanel = document.getElementById("filterPanel");

filterToggle.addEventListener("click", () => {
    filterPanel.classList.toggle("hidden");

    const isOpen = !filterPanel.classList.contains("hidden");

    filterToggle.classList.toggle("active", isOpen);
    filterToggle.setAttribute("aria-expanded", isOpen);
});

// Export GitHub data as JSON
exportJsonButton.addEventListener("click", () => {
    const username = usernameInput.value.trim();

    if (!username) {
        return;
    }

    window.location.href =
        `${API_BASE_URL}/api/export/${encodeURIComponent(username)}/json`;
});

// Export GitHub data as XML
exportXmlButton.addEventListener("click", () => {
    const username = usernameInput.value.trim();

    if (!username) {
        return;
    }

    window.location.href =
        `${API_BASE_URL}/api/export/${encodeURIComponent(username)}/xml`;
});
