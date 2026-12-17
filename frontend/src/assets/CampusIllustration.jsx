import React from 'react';

export default function CampusIllustration({ className = '' }) {
  return (
    <svg viewBox="0 0 260 120" className={className} fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <rect x="20" y="55" width="220" height="55" rx="6" fill="url(#campusGrad)" fillOpacity="0.85" stroke="rgba(255,255,255,0.22)" />
      <rect x="95" y="32" width="70" height="78" rx="4" fill="#1E1B4B" stroke="rgba(255,255,255,0.25)" />
      <path d="M130 12 C112 12 102 22 102 32 H158 C158 22 148 12 130 12 Z" fill="#38BDF8" fillOpacity="0.7" />
      <circle cx="130" cy="10" r="3" fill="#FDE047" />
      {[35, 55, 75, 175, 195, 215].map((x) => (
        <rect key={x} x={x} y="68" width="10" height="14" rx="2" fill="#93C5FD" fillOpacity="0.55" />
      ))}
      <rect x="118" y="82" width="24" height="28" rx="3" fill="#0F172A" />
      <defs>
        <linearGradient id="campusGrad" x1="20" y1="55" x2="240" y2="110" gradientUnits="userSpaceOnUse">
          <stop stopColor="#312E81" />
          <stop offset="1" stopColor="#1D4ED8" />
        </linearGradient>
      </defs>
    </svg>
  );
}
