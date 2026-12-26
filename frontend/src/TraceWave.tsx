export default function TraceWave() {
  return (
    <svg viewBox="0 0 680 365" fill="none" aria-hidden="true">
      <defs>
        <linearGradient id="trace-ink">
          <stop stopColor="#4595ff" />
          <stop offset=".52" stopColor="#36ead2" />
          <stop offset="1" stopColor="#b2ffdc" />
        </linearGradient>
      </defs>
      <g stroke="url(#trace-ink)">
        {Array.from({ length: 38 }, (_, i) => (
          <path
            key={i}
            strokeOpacity={0.58 - i * 0.013}
            strokeWidth=".9"
            d={`M-5 ${225 + i * 3} C130 ${225 + i * 3} 118 ${75 + i * 6} 245 ${90 + i * 5} S390 ${300 - i * 5} 510 ${170 + i * 2} S640 ${30 + i * 6} 700 ${38 + i * 4}`}
          />
        ))}
        <path
          strokeWidth="3"
          d="M-5 225 C130 225 118 75 245 90 S390 300 510 170 S640 30 700 38"
        />
      </g>
      {[
        [91, 187],
        [245, 90],
        [405, 205],
        [565, 111],
      ].map(([x, y], i) => (
        <g key={x} transform={`translate(${x} ${y})`}>
          <circle
            r="20"
            fill="#60ffdf"
            opacity=".1"
            className="auth-pulse"
            style={{ animationDelay: i * 0.7 + "s" }}
          />
          <circle r="10" fill="#0b2034" stroke="#6dffe1" strokeWidth="2" />
          <circle r="4" fill="#aaffea" />
        </g>
      ))}
    </svg>
  );
}
