import React from 'react';

export default function RobotMascot({ className = '', size = 110 }) {
  return (
    <svg width={size} height={size} viewBox="0 0 120 120" className={className} fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
      <circle cx="60" cy="60" r="52" fill="url(#glowBg)" fillOpacity="0.35" />
      <path d="M35 28 L60 16 L85 28 L60 38 Z" fill="#6366F1" stroke="#A5B4FC" strokeWidth="1.5" />
      <rect x="34" y="38" width="52" height="40" rx="16" fill="#1E1B4B" stroke="#38BDF8" strokeWidth="2" />
      <rect x="42" y="47" width="36" height="20" rx="8" fill="#050816" />
      <circle cx="52" cy="57" r="4" fill="#22D3EE" />
      <circle cx="68" cy="57" r="4" fill="#22D3EE" />
      <rect x="40" y="82" width="40" height="24" rx="10" fill="url(#bodyGrad)" stroke="#A78BFA" strokeWidth="1.5" />
      <defs>
        <radialGradient id="glowBg" cx="0" cy="0" r="1" gradientUnits="userSpaceOnUse" gradientTransform="translate(60 60) rotate(90) scale(52)">
          <stop stopColor="#22D3EE" />
          <stop offset="1" stopColor="#7C3AED" stopOpacity="0" />
        </radialGradient>
        <linearGradient id="bodyGrad" x1="40" y1="82" x2="80" y2="106" gradientUnits="userSpaceOnUse">
          <stop stopColor="#7C3AED" />
          <stop offset="1" stopColor="#3B82F6" />
        </linearGradient>
      </defs>
    </svg>
  );
}
