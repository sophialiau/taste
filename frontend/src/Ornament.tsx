/** Fine penwork inspired by the supplied stationery references. */
export function Flourish({ className = "" }: { className?: string }) {
  return (
    <svg
      className={className}
      viewBox="0 0 200 38"
      fill="none"
      aria-hidden="true"
    >
      <g stroke="currentColor" strokeWidth=".85" strokeLinecap="round">
        <path d="M100 22C82 22 77 7 61 8C46 9 49 27 60 24C68 22 61 14 57 19M100 22C118 22 123 7 139 8C154 9 151 27 140 24C132 22 139 14 143 19" />
        <path d="M100 22C76 31 37 29 18 17C7 10 2 19 9 22M100 22C124 31 163 29 182 17C193 10 198 19 191 22M100 16V29M96 22H104" />
        <path d="M83 28C65 36 30 33 24 29M117 28C135 36 170 33 176 29" />
      </g>
      <path d="M100 8L103 12L100 16L97 12Z" fill="currentColor" />
    </svg>
  );
}

export function FrameCorners() {
  return (
    <svg
      className="frame-corners"
      viewBox="0 0 600 460"
      preserveAspectRatio="none"
      fill="none"
      aria-hidden="true"
    >
      <defs>
        <g id="pen-corner" stroke="currentColor" strokeWidth=".85">
          <path d="M12 86V30C12 20 20 12 30 12H95M20 74V35C20 25 25 20 35 20H80" />
          <path d="M12 54C35 54 52 39 49 26C46 11 25 20 31 32C36 41 45 32 39 28M54 12C54 35 39 52 26 49C11 46 20 25 32 31" />
          <path d="M13 82C7 71 18 66 22 71C27 79 17 86 12 92M82 13C71 7 66 18 71 22C79 27 86 17 92 12" />
        </g>
      </defs>
      <use href="#pen-corner" />
      <use href="#pen-corner" transform="translate(600 0) scale(-1 1)" />
      <use href="#pen-corner" transform="translate(0 460) scale(1 -1)" />
      <use href="#pen-corner" transform="translate(600 460) scale(-1 -1)" />
    </svg>
  );
}
