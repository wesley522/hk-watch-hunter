export default function Footer() {
  return (
    <footer className="bg-gray-50 border-t border-gray-200 mt-20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-14">
        <div className="grid grid-cols-1 md:grid-cols-4 gap-10">
          {/* Brand */}
          <div className="md:col-span-1">
            <div className="flex items-center gap-2 mb-4">
              <div className="w-7 h-7 bg-black rounded-sm flex items-center justify-center">
                <span className="text-white font-serif text-xs font-bold">H</span>
              </div>
              <span className="text-sm font-semibold tracking-wide">HK WATCH HUNTER</span>
            </div>
            <p className="text-sm text-gray-500 leading-relaxed">
              Hong Kong&apos;s most comprehensive watch marketplace. Zero sales tax. Verified dealers. Real-time pricing.
            </p>
          </div>

          {/* Buy */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-4">Buy</h4>
            <ul className="space-y-2.5 text-sm text-gray-600">
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">All Watches</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">New Arrivals</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Hot Deals</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Auctions</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Dealers</a></li>
            </ul>
          </div>

          {/* Sell */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-4">Sell</h4>
            <ul className="space-y-2.5 text-sm text-gray-600">
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Sell Your Watch</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Trade-In</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Consignment</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Dealer Portal</a></li>
            </ul>
          </div>

          {/* Support */}
          <div>
            <h4 className="text-xs font-semibold uppercase tracking-wider text-gray-400 mb-4">Support</h4>
            <ul className="space-y-2.5 text-sm text-gray-600">
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Authentication Guide</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Buyer Protection</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Shipping & Returns</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">Contact Us</a></li>
              <li><a href="javascript:void(0)" className="hover:text-black transition-colors">FAQ</a></li>
            </ul>
          </div>
        </div>

        <div className="border-t border-gray-200 mt-12 pt-8 flex flex-col sm:flex-row items-center justify-between gap-4">
          <p className="text-xs text-gray-400">
            &copy; 2026 HK Watch Hunter. Not affiliated with any watch brand.
          </p>
          <div className="flex items-center gap-6 text-xs text-gray-400">
            <a href="javascript:void(0)" className="hover:text-gray-600 transition-colors">Privacy</a>
            <a href="javascript:void(0)" className="hover:text-gray-600 transition-colors">Terms</a>
            <a href="javascript:void(0)" className="hover:text-gray-600 transition-colors">Cookies</a>
          </div>
        </div>
      </div>
    </footer>
  );
}
