interface DealOfDayProps {
  onViewDeal?: () => void;
}

export default function DealOfDay({ onViewDeal }: DealOfDayProps) {
  return (
    <section className="bg-gray-900 text-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-10 sm:py-12">
        <div className="flex flex-col md:flex-row items-center gap-8 md:gap-12">
          {/* Text */}
          <div className="flex-1 text-center md:text-left">
            <span className="inline-block px-2.5 py-1 bg-red-600 text-white text-[11px] font-bold uppercase tracking-wider rounded mb-4">
              Deal of the Day
            </span>
            <h2 className="text-2xl sm:text-3xl font-semibold mb-2">Tudor Black Bay 58</h2>
            <p className="text-gray-400 text-sm mb-1">Reference M79030N &middot; Unworn &middot; Full Set</p>
            <div className="mt-4 flex flex-col sm:flex-row items-center gap-3 md:gap-6">
              <div>
                <span className="text-3xl font-bold">HK$ 22,000</span>
              </div>
              <div className="text-sm text-gray-400">
                <span className="line-through">HK$ 26,000</span>
                <span className="text-green-400 ml-2 font-medium">Save HK$ 4,000</span>
              </div>
            </div>
            <button
              onClick={onViewDeal}
              className="mt-6 bg-white text-gray-900 px-6 py-2.5 rounded-md text-sm font-semibold hover:bg-gray-100 transition-colors cursor-pointer"
            >
              View This Deal
            </button>
          </div>

          {/* Image */}
          <div className="flex-shrink-0 w-48 h-48 sm:w-56 sm:h-56 rounded-lg overflow-hidden">
            <img
              src="https://images.unsplash.com/photo-1522312346375-d1a52e2b99b3?w=500&h=500&fit=crop"
              alt="Tudor Black Bay 58"
              className="w-full h-full object-cover"
              loading="lazy"
            />
          </div>
        </div>
      </div>
    </section>
  );
}
