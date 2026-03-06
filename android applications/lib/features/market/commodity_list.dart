import 'package:flutter/material.dart';

class CommodityList extends StatelessWidget {
  final List<String> commodities;
  final ValueChanged<String>? onTap;

  const CommodityList({
    super.key,
    required this.commodities,
    this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    if (commodities.isEmpty) {
      return const Center(child: Text('No commodities available'));
    }
    return ListView.separated(
      itemCount: commodities.length,
      separatorBuilder: (_, __) => const Divider(height: 1),
      itemBuilder: (context, index) {
        final item = commodities[index];
        return ListTile(
          title: Text(item),
          onTap: onTap == null ? null : () => onTap!(item),
        );
      },
    );
  }
}
