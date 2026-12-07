
document.addEventListener("DOMContentLoaded", () => {
    // 1. Show toolbar only on the admin dashboard
    const currentPath = window.location.pathname.replace(/\/+$/, "");

    if (currentPath !== "/admin") {
        return;
    }

    // 2. Prevent duplicate toolbar
    if (document.querySelector(".custom-admin-toolbar")) {
        return;
    }

    // 3. Get Django dashboard data
    const usernameElement = document.getElementById("admin-username-data");
    const configElement = document.getElementById("admin-toolbar-config");

    const username = usernameElement
        ? JSON.parse(usernameElement.textContent)
        : "Admin";

    const config = configElement
        ? JSON.parse(configElement.textContent)
        : {};

    // 4. Create toolbar
    const toolbar = document.createElement("div");

    toolbar.className = "custom-admin-toolbar";

    toolbar.innerHTML = `
        <!-- Notification button -->
        <div class="navbar-dropdown-wrapper">

            <button
                class="navbar-icon-button"
                id="notification-button"
                type="button"
                aria-label="Notifications"
                aria-expanded="false"
            >
                <svg viewBox="0 0 24 24"
                     fill="none"
                     stroke="currentColor"
                     stroke-width="1.8"
                     stroke-linecap="round"
                     stroke-linejoin="round">

                    <path d="M18 8a6 6 0 0 0-12 0c0 7-3 7-3 9h18c0-2-3-2-3-9"/>
                    <path d="M10 21h4"/>
                </svg>

                <span class="notification-count">3</span>
            </button>

            <div
                class="navbar-dropdown notification-dropdown"
                id="notification-dropdown"
            >
                <div class="dropdown-heading">
                    Notifications
                </div>

                <div class="notification-empty">
                    You have 3 unread notifications.
                </div>
            </div>

        </div>

        <!-- Admin profile -->
        <div class="navbar-dropdown-wrapper">

            <button
                class="navbar-profile-button"
                id="profile-button"
                type="button"
                aria-expanded="false"
            >
                <span class="profile-avatar">
                    <svg viewBox="0 0 24 24"
                         fill="none"
                         stroke="currentColor"
                         stroke-width="1.8"
                         stroke-linecap="round"
                         stroke-linejoin="round">

                        <circle cx="12" cy="8" r="4"/>
                        <path d="M5 21v-2a7 7 0 0 1 14 0v2"/>
                    </svg>
                </span>

                <span class="profile-username"></span>

                <svg class="dropdown-arrow"
                     viewBox="0 0 24 24"
                     fill="none"
                     stroke="currentColor"
                     stroke-width="2">

                    <path d="m7 10 5 5 5-5"/>
                </svg>
            </button>

            <div
                class="navbar-dropdown profile-dropdown"
                id="profile-dropdown"
            >
                <!-- Theme switcher -->
                <div class="dropdown-heading">
                    Appearance
                </div>

                <div class="theme-switcher">
                    <button type="button" data-theme="light">
                        Light
                    </button>

                    <button type="button" data-theme="dark">
                        Dark
                    </button>

                    <button type="button" data-theme="system">
                        System
                    </button>
                </div>

                <div class="dropdown-divider"></div>

                <!-- View site -->
                <a href="${config.siteUrl || '/'}">
                    View Site
                </a>

                <!-- Change password -->
                <a href="${config.passwordUrl || '/admin/password_change/'}">
                    Change Password
                </a>

                <!-- Logout -->
                <button
                    type="button"
                    class="logout-link"
                    id="logout-button"
                >
                    Log Out
                </button>
            </div>

        </div>
    `;

    // 5. Safely display username
    toolbar.querySelector(".profile-username").textContent = username;

    // 6. Add toolbar to page
    document.body.appendChild(toolbar);

    // 7. Get elements
    const notificationButton = toolbar.querySelector("#notification-button");
    const profileButton = toolbar.querySelector("#profile-button");

    const notificationDropdown = toolbar.querySelector("#notification-dropdown");
    const profileDropdown = toolbar.querySelector("#profile-dropdown");

    // 8. Close all dropdowns
    function closeDropdowns() {
        notificationDropdown.classList.remove("show");
        profileDropdown.classList.remove("show");

        notificationButton.setAttribute("aria-expanded", "false");
        profileButton.setAttribute("aria-expanded", "false");
    }

    // 9. Notification dropdown
    notificationButton.addEventListener("click", (event) => {
        event.stopPropagation();

        const isOpen = notificationDropdown.classList.contains("show");

        closeDropdowns();

        if (!isOpen) {
            notificationDropdown.classList.add("show");
            notificationButton.setAttribute("aria-expanded", "true");
        }
    });

    // 10. Profile dropdown
    profileButton.addEventListener("click", (event) => {
        event.stopPropagation();

        const isOpen = profileDropdown.classList.contains("show");

        closeDropdowns();

        if (!isOpen) {
            profileDropdown.classList.add("show");
            profileButton.setAttribute("aria-expanded", "true");
        }
    });

    // 11. Close dropdowns when clicking outside
    document.addEventListener("click", closeDropdowns);

    // 12. Close dropdowns with Escape
    document.addEventListener("keydown", (event) => {
        if (event.key === "Escape") {
            closeDropdowns();
        }
    });

    // 13. Prevent dropdown clicks from closing themselves
    toolbar.addEventListener("click", (event) => {
        event.stopPropagation();
    });

    // 14. Theme switcher
    const themeButtons = toolbar.querySelectorAll("[data-theme]");

    themeButtons.forEach((button) => {
        button.addEventListener("click", () => {
            const theme = button.dataset.theme;

            // Find Unfold's existing theme controls
            const unfoldThemeButton = document.querySelector(
                `[data-theme="${theme}"]:not(.custom-admin-toolbar [data-theme])`
            );

            if (unfoldThemeButton) {
                unfoldThemeButton.click();
            }
        });
    });

    // 15. Logout
    const logoutButton = toolbar.querySelector("#logout-button");

    logoutButton.addEventListener("click", () => {
        const logoutForm = document.getElementById("admin-logout-form");

        if (logoutForm) {
            logoutForm.submit();
        } else {
            console.error("Django logout form was not found.");
        }
    });
});
