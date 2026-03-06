import 'package:flutter/material.dart';

class PriceTrendCard extends StatelessWidget {
  final String commodity;
  final double currentPrice;
  final double changePercent;

  const PriceTrendCard({
    super.key,
    required this.commodity,
    required this.currentPrice,
    required this.changePercent,
  });

  @override
  Widget build(BuildContext context) {
    final up = changePercent >= 0;
    final color = up ? Colors.green : Colors.red;
    return Card(
      child: ListTile(
        title: Text(commodity),
        subtitle: Text('Rs ${currentPrice.toStringAsFixed(2)}'),
        trailing: Text(
          '${up ? '+' : ''}${changePercent.toStringAsFixed(1)}%',
          style: TextStyle(color: color, fontWeight: FontWeight.bold),
        ),
      ),
    );
  }
}
