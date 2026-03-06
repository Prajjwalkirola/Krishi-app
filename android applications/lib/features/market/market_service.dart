import 'package:krishi_app/core/network/api_client.dart';

/// Market prices via Agmarknet / data.gov.in.
/// Set DATA_GOV_IN_API_KEY in ML service .env for live data.
class MarketService {
  Future<MarketPricesResult> getPrices({String? commodity}) async {
    final q = commodity != null && commodity.isNotEmpty
        ? '?commodity=${Uri.encodeComponent(commodity)}'
        : '';
    final data = await ApiClient.mlGet('/market/prices$q');
    return MarketPricesResult.fromJson(data);
  }
}

class MarketPricesResult {
  final List<CommodityPrice> prices;
  final String source;

  MarketPricesResult({required this.prices, required this.source});

  factory MarketPricesResult.fromJson(Map<String, dynamic> json) {
    final list = json['prices'] as List<dynamic>? ?? [];
    return MarketPricesResult(
      prices: list.map((e) => CommodityPrice.fromJson(Map<String, dynamic>.from(e as Map))).toList(),
      source: json['source'] ?? 'fallback',
    );
  }
}

class CommodityPrice {
  final String commodity;
  final num modalPrice;
  final num? minPrice;
  final num? maxPrice;
  final String? market;

  CommodityPrice({
    required this.commodity,
    required this.modalPrice,
    this.minPrice,
    this.maxPrice,
    this.market,
  });

  factory CommodityPrice.fromJson(Map<String, dynamic> json) {
    return CommodityPrice(
      commodity: json['commodity']?.toString() ?? 'Unknown',
      modalPrice: (json['modal_price'] ?? json['max_price'] ?? 0).toDouble(),
      minPrice: json['min_price'] != null ? (json['min_price'] as num).toDouble() : null,
      maxPrice: json['max_price'] != null ? (json['max_price'] as num).toDouble() : null,
      market: json['market']?.toString(),
    );
  }

  String get priceDisplay => '₹${modalPrice.toStringAsFixed(0)}/q';
}
