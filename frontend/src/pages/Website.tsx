import { useState } from "react";
import {
  ArrowRight,
  ArrowDown,
  CircleCheck,
  CircleX,
  GitBranch,
  Boxes,
  FileInput,
  ListChecks,
  UserRound,
  Menu,
  X,
  ArrowUpRight,
} from "lucide-react";
import ThemeToggle from "../ThemeToggle";
import logo from "../assets/logo/agentprobe.svg";
import "../index.css";
import "./website.css";

const base = import.meta.env.BASE_URL;
const local = base === "/";
const repo = "https://github.com/AkuNaru13/AgentProbe";
const route = location.pathname
  .slice(base.length)
  .split("/")[0]
  .replace(/^index\.html$/, "");
const links = ["Home", "Features", "Pricing", "About", "Contact"];
function NavBar() {
  const [open, setOpen] = useState(false);
  return (
    <header className="sticky top-0 z-10 border-b border-[var(--line)] bg-[var(--surface)]">
      <div className="wrap flex items-center gap-3 py-4">
        <a
          href={base}
          aria-label="Home"
          className="flex items-center gap-2 font-bold tracking-tight text-xl mr-auto"
        >
          <img width="36" height="36" alt="" src={logo} />
          AgentProbe
        </a>
        <nav aria-label="Main" id="links" className={open ? "expanded" : ""}>
          {links.map((name) => {
            const path = name === "Home" ? "" : name.toLowerCase();
            return (
              <a
                key={name}
                aria-current={path === route ? "page" : undefined}
                href={base + (path ? path + "/" : "")}
              >
                {name}
              </a>
            );
          })}
          {local && <a href="/login">Log in</a>}
        </nav>
        <ThemeToggle />
        <a
          className="cta small hidden sm:flex"
          href={local ? "/auth/register" : base + "#contact"}
        >
          {local ? "Sign up" : "Get Started"} <ArrowRight size={16} />
        </a>
        <button
          className="btn btn-circle btn-sm lg:hidden"
          aria-label="Navigation menu"
          aria-controls="links"
          aria-expanded={open}
          onClick={() => setOpen(!open)}
        >
          {open ? <X size={18} /> : <Menu size={18} />}
        </button>
      </div>
    </header>
  );
}

function Trace() {
  const [fixed, setFixed] = useState(false);
  return (
    <section className="trace" aria-label="Example trace">
      <div className="flex items-center justify-between gap-2 mb-7">
        <span className="flex items-center gap-2 font-mono text-xs text-teal-200">
          <GitBranch size={16} /> SAMPLE TRACE
        </span>
        <button
          aria-label={fixed ? "Show regression" : "Show fix"}
          className="text-xs border rounded-lg border-slate-500 px-3 py-2 hover:bg-slate-700"
          onClick={() => setFixed(!fixed)}
        >
          {fixed ? "Show regression" : "Show fix"}
        </button>
      </div>
      <h2>Cancel an order</h2>
      <div className="mt-5">
        {[
          "Look up order #1042",
          "Verify customer",
          fixed ? "Cancel order" : "Issue refund",
        ].map((step, i) => {
          const fail = i === 2 && !fixed;
          return (
            <div
              className="flex items-center gap-3 py-4 border-t border-slate-700"
              key={step}
            >
              <span className="text-slate-400 font-mono text-xs">0{i + 1}</span>
              {step}
              <span
                className={
                  "ml-auto flex gap-1 items-center text-xs " +
                  (fail ? "text-rose-300" : "text-teal-300")
                }
              >
                {fail ? <CircleX size={16} /> : <CircleCheck size={16} />}
                {fail ? "Fail" : "Pass"}
              </span>
            </div>
          );
        })}
      </div>
      <p
        aria-live="polite"
        className="bg-slate-800 rounded-lg p-4 font-mono text-xs leading-6"
      >
        {fixed
          ? "Pass · cancel_order called as expected"
          : "Expected cancel_order, got issue_refund"}
      </p>
    </section>
  );
}
const cards = [
  {
    Icon: ListChecks,
    title: "Deterministic assertions",
    text: "Check recorded actions against rules. See pass, fail or unknown when evidence is missing.",
  },
  {
    Icon: Boxes,
    title: "Docker Compose workflow",
    text: "Run locally or in CI. Start the API and dashboard together with one command.",
  },
  {
    Icon: FileInput,
    title: "JSON and CSV trace import",
    text: "Preview redactions, check for errors and turn a recording into a reusable scenario.",
  },
];
function Features({ home = false }) {
  const Heading = home ? "h2" : "h1";
  return (
    <section id="features" className="blockspace">
      <Heading>From trace to test</Heading>
      <div className="cards">
        {cards.map(({ Icon, title, text }) => (
          <article
            key={title}
            className="panel animate-fade-in duration-160 ease-out transition-transform hover:-translate-y-0.5"
          >
            <Icon className="text-[var(--focus)] mb-6" size={28} />
            <h3>{title}</h3>
            <p>{text}</p>
          </article>
        ))}
      </div>
      <a
        className="cta mt-8"
        rel="noopener noreferrer"
        href={repo + "#installation"}
      >
        Installation guide <ArrowUpRight size={18} />
      </a>
    </section>
  );
}
function Pricing() {
  return (
    <section className="blockspace">
      <h1>Pricing</h1>
      <div className="cards">
        {[
          [
            "Community",
            "Free · ₹0",
            "Self-host all core features with no license limits.",
          ],
          [
            "Pro",
            "Planned",
            "A hosted dashboard for teams. Unavailable today.",
          ],
          [
            "Enterprise",
            "Planned",
            "Managed deployments and support. Unavailable today.",
          ],
        ].map(([name, price, desc]) => (
          <article key={name} className="panel">
            <h2>{name}</h2>
            <strong className="block mt-4 text-xl">{price}</strong>
            <p className="hidden sm:block">{desc}</p>
          </article>
        ))}
      </div>
      <h2 className="mt-12">Why AgentProbe?</h2>
      <ul className="list-disc pl-6 mt-4 space-y-2">
        <li>Keep traces on your own infrastructure.</li>
        <li>Review the evidence for each verdict.</li>
        <li>Run tests without a paid model API.</li>
      </ul>
    </section>
  );
}
function About() {
  return (
    <section className="blockspace grid items-center gap-10 lg:grid-cols-2">
      <div>
        <h1>About AgentProbe</h1>
        <p className="copy">
          An agent can give the right answer after taking the wrong action. A
          refund and a cancellation might both end with “Done.” AgentProbe lets
          you check what actually happened.
        </p>
        <p className="copy">
          Our mission is to make agent regressions easy to reproduce, inspect
          and prevent with local, open-source tools.
        </p>
        <div className="mt-8 flex flex-wrap gap-5 items-center">
          <a className="cta" href="http://127.0.0.1:5173/">
            Try it locally <ArrowRight size={18} />
          </a>
          <a
            className="inline-flex items-center gap-3 underline"
            rel="noopener noreferrer"
            href={repo}
          >
            <UserRound
              className="rounded-full bg-[var(--soft)] p-2"
              size={44}
            />
            AkuNaru13 and contributors
          </a>
        </div>
      </div>
      <figure>
        <img
          className="rounded-xl shadow-lg w-full"
          width="720"
          height="460"
          src={base + "dashboard-example.svg"}
          alt="Trace dashboard with three sample runs. The order cancellation passed, the refund failed and the ownership check lacks evidence."
        />
        <figcaption className="text-sm mt-4 text-[var(--secondary)]">
          Example dashboard · Synthetic traces
        </figcaption>
      </figure>
    </section>
  );
}
function ContactForm({ home = false }) {
  const Heading = home ? "h2" : "h1";
  const email = import.meta.env.VITE_CONTACT_EMAIL;
  return (
    <section className="blockspace" id="contact">
      <Heading>Get in touch</Heading>
      <p className="copy">
        Have a question or a workflow to suggest? Leave out API keys and private
        traces.
      </p>
      {email ? (
        <form
          className="grid gap-5 mt-6 max-w-xl"
          onSubmit={(event) => {
            event.preventDefault();
            const data = new FormData(event.currentTarget);
            const body =
              data.get("message") +
              "\n\n" +
              data.get("name") +
              " <" +
              data.get("email") +
              ">";
            location.href =
              "mailto:" +
              email +
              "?subject=AgentProbe%20inquiry&body=" +
              encodeURIComponent(body);
          }}
        >
          <label htmlFor="name">
            Name
            <input
              id="name"
              name="name"
              autoComplete="name"
              required
              maxLength={80}
            />
          </label>
          <label htmlFor="email">
            Email
            <input
              id="email"
              type="email"
              name="email"
              autoComplete="email"
              required
              maxLength={160}
            />
          </label>
          <label htmlFor="message">
            Message
            <textarea
              id="message"
              name="message"
              rows={5}
              maxLength={900}
              required
            />
          </label>
          <button aria-label="Open email draft" className="cta">
            Open email draft <ArrowUpRight size={18} />
          </button>
          <small>Review and send in your email app, or write to {email}.</small>
        </form>
      ) : (
        <form
          className="grid gap-4 mt-6 max-w-xl"
          method="get"
          action={repo + "/issues/new"}
        >
          <label htmlFor="topic">
            Issue title
            <input
              id="topic"
              name="title"
              maxLength={120}
              required
              placeholder="What would you like to discuss?"
            />
          </label>
          <small>
            GitHub will receive the title. Review the draft there before posting
            publicly.
          </small>
          <button className="cta" aria-label="Start a public GitHub issue">
            Start a public GitHub issue <ArrowUpRight size={18} />
          </button>
        </form>
      )}
      <a
        className="inline-block underline mt-6"
        rel="noopener noreferrer"
        href={repo}
      >
        AgentProbe on GitHub
      </a>
    </section>
  );
}
function Home() {
  return (
    <>
      <section className="hero-grid grid items-center gap-12 lg:grid-cols-[1.15fr_1fr]">
        <div>
          <div className="flex items-center gap-2 text-sm font-semibold text-[var(--focus)] mb-5">
            <img src={logo} alt="" width="26" height="26" />
            Open source · MIT licensed
          </div>
          <h1>
            Run, replay &amp; assert AI‑agent trajectories locally – zero cloud,
            zero cost.
          </h1>
          <p className="copy animate-fade-in">
            Turn recorded traces into repeatable tests. See which action
            changed, where it happened and why the check failed.
          </p>
          <ul className="mt-5 grid list-disc gap-1 pl-5 text-sm text-[var(--secondary)] marker:text-[var(--link)]">
            <li>Run locally at ₹0 with JWT sign-in and no cloud account</li>
            <li>Import JSON or CSV into your dashboard</li>
            <li>Explore each step in the 3-D viewer</li>
          </ul>
          <div className="flex flex-wrap gap-5 mt-8">
            <a className="cta" href={local ? "/auth/register" : "#contact"}>
              Get Early Access <ArrowRight size={18} />
            </a>
            <a
              className="inline-flex items-center gap-1 font-semibold"
              href="#features"
            >
              Features <ArrowDown size={18} />
            </a>
            {local && (
              <a
                className="inline-flex items-center font-semibold"
                href="/login"
              >
                Log in
              </a>
            )}
          </div>
        </div>
        <Trace />
      </section>
      <section className="blockspace text-center">
        <h2>How it works</h2>
        <ol className="grid sm:grid-cols-3 gap-5 my-7">
          {(
            [
              [FileInput, "Record", "Import a JSON or CSV trace."],
              [ListChecks, "Assert", "Set expectations for each step."],
              [
                GitBranch,
                "Regress",
                "Compare the next run with your baseline.",
              ],
            ] as const
          ).map(([Icon, label, copy], i) => (
            <li key={label}>
              <Icon
                className="mx-auto mb-3 text-[var(--link)]"
                aria-hidden="true"
              />
              <strong>
                {i + 1}. {label}
              </strong>
              <p>{copy}</p>
            </li>
          ))}
        </ol>
        <details>
          <summary className="cursor-pointer font-semibold">
            Watch the 2-minute demo
          </summary>
          <img
            src={base + "demo.gif"}
            loading="lazy"
            alt="AgentProbe demo of importing, asserting and comparing order traces"
            width="800"
            height="410"
            className="rounded-lg shadow-lg max-w-full mx-auto my-6"
          />
        </details>
      </section>
      <Features home />
      <ContactForm home />
    </>
  );
}
const pages: Record<string, typeof Features> = {
  "": Home,
  features: Features,
  pricing: Pricing,
  about: About,
  contact: ContactForm,
};
const Page = pages[route] ?? Home;
export default function Website() {
  return (
    <div className="site">
      <NavBar />
      <main className={route ? "wrap page-enter" : "wrap"}>
        <Page />
      </main>
      <footer className="wrap py-8 border-t border-[var(--line)] text-sm">
        AgentProbe ·{" "}
        <a rel="noopener noreferrer" href={repo + "/blob/main/LICENSE"}>
          MIT License
        </a>
      </footer>
    </div>
  );
}
