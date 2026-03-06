import 'package:flutter/material.dart';

import 'commodity_list.dart';

class MarketPriceScreen extends StatelessWidget {
  const MarketPriceScreen({super.key});

  @override
  Widget build(BuildContext context) {
    final commodities = <String>['Wheat', 'Rice', 'Maize', 'Cotton'];
    return Scaffold(
      appBar: AppBar(title: const Text('Market Prices')),
      body: CommodityList(
        commodities: commodities,
        onTap: (item) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Selected: $item')),
          );
        },
      ),
    );
  }
}
