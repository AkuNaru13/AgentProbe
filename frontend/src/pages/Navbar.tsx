import { api, forget } from "../session";
export default function Navbar({ email }: { email?: string }) {
  return (
    <nav
      aria-label="Account"
      className="flex items-center justify-end flex-wrap gap-3 text-sm min-w-0"
    >
      <a className="hover:underline" href="/about">
        About
      </a>
      <a className="hover:underline" href="/contact">
        Contact
      </a>
      {email ? (
        <>
          <span className="truncate max-w-[28vw] sm:max-w-52">{email}</span>
          <button
            aria-label="Log out"
            className="btn btn-sm"
            onClick={async () => {
              if (
                document.querySelector("[data-unsaved]") &&
                !confirm("Discard unsaved changes?")
              )
                return;
              try {
                await api("/auth/logout", "POST");
              } catch {
                alert(
                  "Server logout unconfirmed. This tab will clear the session.",
                );
              } finally {
                forget();
                location.replace("/login");
              }
            }}
          >
            Log out
          </button>
        </>
      ) : (
        <>
          <a href="/login">Log in</a>
          <a href="/signup">Sign up</a>
        </>
      )}
    </nav>
  );
}
