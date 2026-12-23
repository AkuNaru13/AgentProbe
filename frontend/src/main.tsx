// SPDX-License-Identifier: MIT
// Copyright (c) 2026 AkuNaru13

// Public pages use ordinary links and can skip the workspace router.
const path = location.pathname.replace(/\/+$/, "").toLowerCase();
const home = path === "" || path === "/index.html";
if (
  (home && !sessionStorage.getItem("jwt")) ||
  ["/features", "/pricing", "/about", "/contact"].includes(path)
) {
  void import("./website-main");
} else {
  void import("./workspace-main");
}
