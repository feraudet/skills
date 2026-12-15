'use client';
import { useState } from 'react';

// One command in a dark ink box, with a copy button. The command scrolls inside its box on narrow screens.
export function CopyCommand({ command, copyLabel, copiedLabel }: { command: string; copyLabel: string; copiedLabel: string }) {
  const [copied, setCopied] = useState(false);
  const [first, ...rest] = command.split(' ');

  async function copy() {
    try {
      await navigator.clipboard.writeText(command);
      setCopied(true);
      setTimeout(() => setCopied(false), 1600);
    } catch {
      setCopied(false);
    }
  }

  return (
    <div className="inline-flex max-w-full items-stretch overflow-hidden rounded-[var(--radius-control)] bg-[#1f3a5f] text-[#f4efe6] ring-1 ring-[#f4efe6]/10">
      <code className="overflow-x-auto whitespace-nowrap px-3.5 py-2.5 font-mono text-[13px]">
        <span className="text-[#f58a68]">{first}</span> {rest.join(' ')}
      </code>
      <button
        type="button"
        onClick={copy}
        className="shrink-0 border-l border-[#f4efe6]/20 px-3 font-title text-[13px] font-semibold transition-colors duration-[var(--speed)] hover:bg-[#f4efe6]/10"
      >
        {copied ? copiedLabel : copyLabel}
      </button>
      <span className="sr-only" aria-live="polite">
        {copied ? copiedLabel : ''}
      </span>
    </div>
  );
}
