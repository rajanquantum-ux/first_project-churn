"""Streamlit OIDC sign-in and company-user allowlist checks."""

from __future__ import annotations

from html import escape

import streamlit as st


def _values(value: object) -> set[str]:
    if isinstance(value, str):
        return {item.strip().lower() for item in value.split(",") if item.strip()}
    if isinstance(value, (list, tuple, set)):
        return {str(item).strip().lower() for item in value if str(item).strip()}
    return set()


def require_company_user() -> tuple[dict, str]:
    """Show a sign-in screen and stop unless the user is allowed and has an ID token."""
    try:
        auth_settings = dict(st.secrets.get("auth", {}))
        access_settings = dict(st.secrets.get("access", {}))
    except Exception:
        auth_settings, access_settings = {}, {}

    required_auth_keys = {
        "redirect_uri", "cookie_secret", "client_id", "client_secret",
        "server_metadata_url",
    }
    if not isinstance(auth_settings, dict) or not required_auth_keys.issubset(auth_settings):
        _show_access_message(
            "Sign-in setup needed",
            "The app owner needs to configure Microsoft sign-in in Streamlit Secrets before anyone can access the workspace.",
            "error",
        )
        st.stop()

    allowed_emails = _values(access_settings.get("allowed_emails", []))
    allowed_domains = _values(access_settings.get("allowed_domains", []))
    if not allowed_emails and not allowed_domains:
        _show_access_message(
            "Company access is not configured",
            "The app owner must approve specific company email addresses or domains before anyone can access the workspace.",
            "error",
        )
        st.stop()

    if not st.user.is_logged_in:
        _show_login_page()
        _, login_column, _ = st.columns([1, 1.2, 1])
        with login_column:
            if st.button("Continue with Microsoft", type="primary", use_container_width=True):
                st.login()
            st.caption("Use your approved company Microsoft account. Your password is entered on Microsoft's sign-in page and is never collected by this app.")
        st.stop()

    user = st.user.to_dict()
    email = str(user.get("email") or user.get("preferred_username") or "").strip().lower()
    domain = email.rsplit("@", 1)[-1] if "@" in email else ""
    if str(user.get("email_verified", "")).strip().lower() in {"false", "0", "no"}:
        _show_access_message(
            "Email is not verified",
            "Microsoft has not verified this email address. Verify it with your account provider, then sign in again.",
            "error",
        )
        if st.button("Sign out and try another account", use_container_width=True):
            st.logout()
        st.stop()
    if not email:
        _show_access_message(
            "Email could not be verified",
            "Microsoft did not provide an email address for this account, so the app cannot check whether it is approved. Ask the app owner to review the account configuration.",
            "error",
        )
        if st.button("Sign out and try another account", use_container_width=True):
            st.logout()
        st.stop()
    if email not in allowed_emails and domain not in allowed_domains:
        _show_access_message(
            "Account not approved",
            f"The Microsoft account {email} is signed in, but it is not on this app's approved user list. Ask the app owner to approve this work account.",
            "warning",
        )
        if st.button("Sign out and try another account", use_container_width=True):
            st.logout()
        st.stop()

    try:
        id_token = st.user.tokens["id"]
    except (AttributeError, KeyError, TypeError):
        id_token = None
    if not id_token:
        _show_access_message(
            "Secure session could not be started",
            "The app did not receive the sign-in token needed to verify this session. Ask the app owner to check the Microsoft sign-in settings.",
            "error",
        )
        st.stop()

    return user, str(id_token)


def _show_login_page() -> None:
    """Render the public entry screen; credentials are handled by Microsoft OIDC."""
    st.markdown(
        """
        <div class="login-wrap">
          <div class="login-card">
            <div class="login-mark">✦</div>
            <div class="login-eyebrow">PULSE · CUSTOMER RETENTION STUDIO</div>
            <h1>Welcome back</h1>
            <p>Sign in to explore churn risk, score customer profiles, and plan thoughtful retention actions.</p>
            <div class="login-security">🔒 &nbsp; Secure sign-in powered by Microsoft</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _show_access_message(title: str, message: str, level: str) -> None:
    """Keep setup and account-denial screens consistent with the sign-in page."""
    safe_title = escape(title)
    safe_message = escape(message)
    st.markdown(
        f'<div class="login-wrap"><div class="login-card login-card-{escape(level)}"><div class="login-mark">✦</div>'
        f'<div class="login-eyebrow">PULSE · CUSTOMER RETENTION STUDIO</div>'
        f'<h1>{safe_title}</h1><p>{safe_message}</p></div></div>',
        unsafe_allow_html=True,
    )
