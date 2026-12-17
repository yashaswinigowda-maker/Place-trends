import React from 'react';
import GlassCard from '../components/GlassCard';

export default function PlaceholderPage({ title, description }) {
  return (
    <GlassCard hover={false} className="p-8">
      <h1 className="text-2xl font-bold text-white">{title}</h1>
      <p className="mt-2 text-sm text-slate-300">{description}</p>
    </GlassCard>
  );
}
