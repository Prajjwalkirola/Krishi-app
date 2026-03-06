import 'dart:convert';
import 'package:http/http.dart' as http;
import 'task_model.dart';
import '../../core/network/network_config.dart';

class TaskService {
  static const Duration _timeout = Duration(seconds: 10);

  Future<http.Response> _requestWithFallback(
      String method, String endpoint) async {
    Exception? lastError;
    for (final base in NetworkConfig.backendApiBaseCandidates) {
      final uri = Uri.parse('$base$endpoint');
      try {
        switch (method) {
          case 'GET':
            return await http.get(uri).timeout(_timeout);
          case 'PUT':
            return await http.put(uri).timeout(_timeout);
          default:
            throw Exception('Unsupported method: $method');
        }
      } catch (e) {
        lastError = Exception(e.toString());
      }
    }
    throw Exception('Network error: ${lastError ?? 'all endpoints failed'}');
  }

  Future<List<Task>> getTasksByCrop(int cropId) async {
    final response = await _requestWithFallback('GET', '/tasks/crop/$cropId');

    if (response.statusCode == 200) {
      final List<dynamic> data = json.decode(response.body);
      return data.map((json) => Task.fromJson(json)).toList();
    } else {
      throw Exception('Failed to load tasks');
    }
  }

  Future<void> markTaskAsComplete(int taskId) async {
    final response =
        await _requestWithFallback('PUT', '/tasks/$taskId/complete');

    if (response.statusCode != 200) {
      throw Exception('Failed to mark task as complete');
    }
  }

  Future<List<Task>> getAllTasks() async {
    // Backend doesn't provide GET /api/tasks. Build a calendar list by
    // collecting tasks per crop.
    final cropsResponse = await _requestWithFallback('GET', '/crops');
    if (cropsResponse.statusCode != 200) {
      throw Exception('Failed to load crops for tasks: ${cropsResponse.body}');
    }

    final List<dynamic> crops = json.decode(cropsResponse.body);
    if (crops.isEmpty) {
      return [];
    }

    final tasks = <Task>[];
    for (final crop in crops) {
      final cropIdRaw =
          crop is Map<String, dynamic> ? crop['id'] : (crop as Map)['id'];
      if (cropIdRaw == null) {
        continue;
      }
      final cropId =
          cropIdRaw is int ? cropIdRaw : int.tryParse(cropIdRaw.toString());
      if (cropId == null) {
        continue;
      }
      try {
        tasks.addAll(await getTasksByCrop(cropId));
      } catch (_) {
        // Skip crop tasks that fail, but keep loading others.
      }
    }
    return tasks;
  }
}
