import 'package:flutter/material.dart';
import 'package:krishi_app/features/market/market_service.dart';

class MarketScreen extends StatefulWidget {
  const MarketScreen({super.key});

  @override
  State<MarketScreen> createState() => _MarketScreenState();
}

class _MarketScreenState extends State<MarketScreen> {
  final _marketService = MarketService();
  final _searchController = TextEditingController();
  MarketPricesResult? _result;
  bool _loading = false;
  String _searchQuery = '';
  static final RegExp _nonAlphaNum = RegExp(r'[^a-z0-9\s]');
  static final RegExp _multiSpace = RegExp(r'\s+');

  // Common crop naming variants seen across mandi data and farmer queries.
  static final List<Set<String>> _aliasGroups = <Set<String>>[
    {'soybean', 'soyabean', 'soya', 'soya bean'},
    {'maize', 'corn', 'makka'},
    {'rice', 'paddy', 'dhan'},
    {'wheat', 'gehun', 'gehu'},
    {'mustard', 'sarson'},
    {'groundnut', 'peanut', 'mungfali', 'moongphali'},
    {'gram', 'bengal gram', 'chana', 'chickpea'},
    {'pigeon pea', 'tur', 'arhar'},
    {'green gram', 'moong', 'mung'},
    {'black gram', 'urad'},
    {'cotton', 'kapas'},
    {'potato', 'aloo', 'aalu'},
    {'onion', 'pyaz'},
    {'tomato', 'tamatar'},
    {'brinjal', 'eggplant', 'baingan'},
    {'lady finger', 'ladies finger', 'bhindi', 'okra'},
    {'chilli', 'chili', 'mirchi'},
    {'sugarcane', 'ganna'},
    {'bajra', 'pearl millet'},
    {'jowar', 'sorghum'},
    {'ragi', 'finger millet'},
  ].map((group) => group.map(_normalizeTextStatic).toSet()).toList();

  @override
  void initState() {
    super.initState();
    _loadPrices();
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  Future<void> _loadPrices() async {
    setState(() => _loading = true);
    try {
      final r = await _marketService.getPrices();
      if (mounted) setState(() => _result = r);
    } catch (_) {
      if (mounted) setState(() => _result = null);
    } finally {
      if (mounted) setState(() => _loading = false);
    }
  }

  void _onSearchChanged(String query) {
    setState(() {
      _searchQuery = query.trim();
    });
  }

  List<CommodityPrice> get _filteredPrices {
    if (_result == null) return [];
    final query = _normalizeText(_searchQuery);
    if (query.isEmpty) return _result!.prices;
    return _result!.prices.where((p) => _matchesQuery(p, query)).toList();
  }

  bool _matchesQuery(CommodityPrice price, String normalizedQuery) {
    final commodity = _normalizeText(price.commodity);
    final market = _normalizeText(price.market ?? '');

    if (commodity.contains(normalizedQuery) || market.contains(normalizedQuery)) {
      return true;
    }

    final queryTokens =
        normalizedQuery.split(' ').where((token) => token.isNotEmpty).toList();
    if (queryTokens.isNotEmpty &&
        queryTokens.every((token) => commodity.contains(token))) {
      return true;
    }

    for (final group in _aliasGroups) {
      final queryInGroup =
          group.any((term) => normalizedQuery.contains(term) || term.contains(normalizedQuery));
      if (!queryInGroup) continue;

      final commodityInGroup = group.any((term) => commodity.contains(term));
      if (commodityInGroup) return true;
    }

    return false;
  }

  String _normalizeText(String value) => _normalizeTextStatic(value);

  static String _normalizeTextStatic(String value) {
    final lower = value.toLowerCase().trim();
    final cleaned = lower.replaceAll(_nonAlphaNum, ' ');
    return cleaned.replaceAll(_multiSpace, ' ').trim();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Market Prices'),
        backgroundColor: const Color(0xFF2E7D32),
        foregroundColor: Colors.white,
      ),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Header Card
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [Color(0xFF2E7D32), Color(0xFF66BB6A)],
                  begin: Alignment.topLeft,
                  end: Alignment.bottomRight,
                ),
                borderRadius: BorderRadius.circular(16),
                boxShadow: [
                  BoxShadow(
                    color: Colors.green.withOpacity(0.3),
                    blurRadius: 10,
                    offset: const Offset(0, 4),
                  ),
                ],
              ),
              child: const Row(
                children: [
                  Icon(Icons.store, color: Colors.white, size: 40),
                  SizedBox(width: 16),
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Text(
                          'Agricultural Market',
                          style: TextStyle(
                            color: Colors.white,
                            fontSize: 20,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                        Text(
                          'Get latest prices of crops and commodities',
                          style: TextStyle(
                            color: Colors.white70,
                            fontSize: 14,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
            const SizedBox(height: 24),

            // Quick Stats
            Row(
              children: [
                Expanded(
                  child: _buildStatCard(
                    icon: Icons.trending_up,
                    title: 'Price Trend',
                    value: '+5.2%',
                    color: Colors.green,
                  ),
                ),
                const SizedBox(width: 12),
                Expanded(
                  child: _buildStatCard(
                    icon: Icons.agriculture,
                    title: 'Commodities',
                    value: '25+',
                    color: Colors.orange,
                  ),
                ),
              ],
            ),
            const SizedBox(height: 16),

            // Search Bar
            TextField(
              controller: _searchController,
              onChanged: _onSearchChanged,
              decoration: InputDecoration(
                hintText: 'Search commodities...',
                prefixIcon: const Icon(Icons.search),
                suffixIcon: _searchQuery.isNotEmpty
                    ? IconButton(
                        icon: const Icon(Icons.clear),
                        onPressed: () {
                          _searchController.clear();
                          _onSearchChanged('');
                        },
                      )
                    : null,
                filled: true,
                fillColor: Colors.grey[100],
                border: OutlineInputBorder(
                  borderRadius: BorderRadius.circular(12),
                  borderSide: BorderSide.none,
                ),
                contentPadding:
                    const EdgeInsets.symmetric(horizontal: 16, vertical: 12),
              ),
            ),
            const SizedBox(height: 24),

            // Market Prices (Agmarknet)
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                const Text(
                  'Market Prices',
                  style: TextStyle(
                    fontSize: 18,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                if (_result?.source == 'fallback')
                  const Text('Sample data',
                      style: TextStyle(fontSize: 11, color: Colors.grey)),
                IconButton(
                  icon: _loading
                      ? const SizedBox(
                          width: 20,
                          height: 20,
                          child: CircularProgressIndicator(strokeWidth: 2))
                      : const Icon(Icons.refresh),
                  onPressed: _loading ? null : _loadPrices,
                ),
              ],
            ),
            const SizedBox(height: 12),
            if (_loading && _result == null)
              const Center(
                  child: Padding(
                padding: EdgeInsets.all(24),
                child: CircularProgressIndicator(),
              ))
            else if (_filteredPrices.isNotEmpty) ...[
              ..._filteredPrices.map((p) => _buildCommodityPrice(
                    p.commodity,
                    p.priceDisplay,
                    '',
                    Colors.green,
                    p.market,
                  )),
            ] else if (_searchQuery.isNotEmpty) ...[
              const Center(
                child: Padding(
                  padding: EdgeInsets.all(24),
                  child: Column(
                    children: [
                      Icon(Icons.search_off, size: 48, color: Colors.grey),
                      SizedBox(height: 8),
                      Text(
                        'No results found',
                        style: TextStyle(color: Colors.grey, fontSize: 16),
                      ),
                      Text(
                        'Try searching for a different commodity',
                        style: TextStyle(color: Colors.grey, fontSize: 12),
                      ),
                    ],
                  ),
                ),
              ),
            ] else ...[
              _buildCommodityPrice('Wheat', '₹2,200/q', '', Colors.green, null),
              _buildCommodityPrice('Rice', '₹1,800/q', '', Colors.green, null),
            ],

            const SizedBox(height: 24),

            const Text(
              'Popular Commodities',
              style: TextStyle(
                fontSize: 18,
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(height: 12),
            if (_result != null)
              ..._result!.prices.take(5).map((p) =>
                  _buildCommodityCard(p.commodity, 'Agri', p.priceDisplay))
            else
              _buildCommodityCard('Wheat', 'Grain', '₹2,200'),
          ],
        ),
      ),
    );
  }

  Widget _buildStatCard({
    required IconData icon,
    required String title,
    required String value,
    required Color color,
  }) {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
        boxShadow: [
          BoxShadow(
            color: Colors.grey.withOpacity(0.1),
            blurRadius: 10,
            offset: const Offset(0, 4),
          ),
        ],
      ),
      child: Column(
        children: [
          Icon(icon, color: color, size: 32),
          const SizedBox(height: 8),
          Text(
            value,
            style: TextStyle(
              fontSize: 20,
              fontWeight: FontWeight.bold,
              color: color,
            ),
          ),
          Text(
            title,
            style: const TextStyle(
              fontSize: 12,
              color: Colors.grey,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCommodityPrice(
      String name, String price, String change, Color changeColor,
      [String? market]) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(12),
        boxShadow: [
          BoxShadow(
            color: Colors.grey.withOpacity(0.1),
            blurRadius: 5,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: const Color(0xFF2E7D32).withOpacity(0.1),
              borderRadius: BorderRadius.circular(10),
            ),
            child: const Icon(Icons.agriculture, color: Color(0xFF2E7D32)),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: const TextStyle(
                    fontWeight: FontWeight.bold,
                    fontSize: 16,
                  ),
                ),
                Text(
                  price + (market != null ? ' • $market' : ''),
                  style: const TextStyle(
                    color: Colors.grey,
                    fontSize: 14,
                  ),
                ),
              ],
            ),
          ),
          if (change.isNotEmpty)
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 4),
              decoration: BoxDecoration(
                color: changeColor.withOpacity(0.1),
                borderRadius: BorderRadius.circular(8),
              ),
              child: Text(
                change,
                style: TextStyle(
                  color: changeColor,
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildCommodityCard(String name, String type, String price) {
    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [Colors.white, Colors.green.withOpacity(0.05)],
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
        ),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.green.withOpacity(0.2)),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: const Color(0xFF2E7D32).withOpacity(0.1),
              borderRadius: BorderRadius.circular(12),
            ),
            child: const Icon(Icons.grass, color: Color(0xFF2E7D32), size: 28),
          ),
          const SizedBox(width: 16),
          Expanded(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  name,
                  style: const TextStyle(
                    fontWeight: FontWeight.bold,
                    fontSize: 16,
                  ),
                ),
                Text(
                  type,
                  style: const TextStyle(
                    color: Colors.grey,
                    fontSize: 13,
                  ),
                ),
              ],
            ),
          ),
          Text(
            price,
            style: const TextStyle(
              color: Color(0xFF2E7D32),
              fontWeight: FontWeight.bold,
              fontSize: 16,
            ),
          ),
        ],
      ),
    );
  }
}
