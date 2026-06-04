import React, { useState, useRef, useEffect } from 'react';

interface SearchBarProps {
  onSearch: (query: string) => void;
}

const SUGGESTIONS = [
  'Rolex Submariner',
  'Patek Philippe Nautilus',
  'Audemars Piguet Royal Oak',
  'Omega Speedmaster',
  'Cartier Santos',
  'Tudor Black Bay',
  'Rolex Daytona',
  'Patek Philippe Aquanaut',
];

export default function SearchBar({ onSearch }: SearchBarProps) {
  const [query, setQuery] = useState('');
  const [showSuggestions, setShowSuggestions] = useState(false);
  const inputRef = useRef<HTMLInputElement>(null);
  const containerRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const handleClickOutside = (e: MouseEvent) => {
      if (containerRef.current && !containerRef.current.contains(e.target as Node)) {
        setShowSuggestions(false);
      }
    };
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSearch(query);
    setShowSuggestions(false);
  };

  const filteredSuggestions = SUGGESTIONS.filter((s) =>
    s.toLowerCase().includes(query.toLowerCase())
  );

  return (
    <div ref={containerRef} className="relative max-w-2xl mx-auto">
      <form onSubmit={handleSubmit} className="relative">
        <div className="relative">
          <div className="absolute inset-y-0 left-0 pl-4 flex items-center pointer-events-none">
            <svg className="w-5 h-5 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
            </svg>
          </div>
          <input
            ref={inputRef}
            type="text"
            value={query}
            onChange={(e) => {
              setQuery(e.target.value);
              setShowSuggestions(e.target.value.length > 0);
            }}
            onFocus={() => setShowSuggestions(query.length > 0)}
            placeholder="Search by brand, model, reference... (e.g. 'Rolex 126610LN under 100k')"
            className="w-full pl-12 pr-32 py-4 bg-gray-800 border border-gray-700 rounded-xl text-gray-100 placeholder-gray-500 focus:outline-none focus:ring-2 focus:ring-amber-500 focus:border-transparent text-lg transition"
          />
          <div className="absolute inset-y-0 right-2 flex items-center">
            <button
              type="submit"
              className="bg-amber-500 hover:bg-amber-400 text-gray-900 px-6 py-2.5 rounded-lg font-semibold transition"
            >
              Search
            </button>
          </div>
        </div>
      </form>

      {/* Smart query examples */}
      <div className="mt-3 flex flex-wrap justify-center gap-2 text-xs">
        <span className="text-gray-500">Try:</span>
        {['Rolex under 100k', 'Patek 5711', 'Unworn Submariner', 'Vintage Omega'].map((example) => (
          <button
            key={example}
            onClick={() => {
              setQuery(example);
              onSearch(example);
            }}
            className="text-amber-500 hover:text-amber-400 transition"
          >
            {example}
          </button>
        ))}
      </div>

      {/* Suggestions dropdown */}
      {showSuggestions && filteredSuggestions.length > 0 && (
        <div className="absolute z-50 w-full mt-2 bg-gray-800 border border-gray-700 rounded-xl shadow-2xl overflow-hidden">
          {filteredSuggestions.map((suggestion) => (
            <button
              key={suggestion}
              onClick={() => {
                setQuery(suggestion);
                onSearch(suggestion);
                setShowSuggestions(false);
              }}
              className="w-full text-left px-4 py-3 hover:bg-gray-700 transition flex items-center space-x-3"
            >
              <svg className="w-4 h-4 text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" />
              </svg>
              <span className="text-gray-300">{suggestion}</span>
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
