import 'package:flutter/material.dart';
import 'package:table_calendar/table_calendar.dart';
import 'package:krishi_app/features/task/task_service.dart';
import 'package:krishi_app/features/task/task_model.dart';

class TaskCalendarScreen extends StatefulWidget {
  final int? cropId;
  const TaskCalendarScreen({super.key, this.cropId});

  @override
  State<TaskCalendarScreen> createState() => _TaskCalendarScreenState();
}

class _TaskCalendarScreenState extends State<TaskCalendarScreen> {
  final _taskService = TaskService();
  late Future<List<Task>> _tasksFuture;
  late Map<DateTime, List<Task>> _events;
  List<Task> _selectedEvents = [];
  DateTime _focusedDay = DateTime.now();
  DateTime? _selectedDay;

  @override
  void initState() {
    super.initState();
    _tasksFuture = widget.cropId != null
        ? _taskService.getTasksByCrop(widget.cropId!)
        : _taskService.getAllTasks();
    _events = {};
    _selectedDay = _focusedDay;
  }

  List<Task> _getEventsForDay(DateTime day) {
    return _events[DateTime(day.year, day.month, day.day)] ?? [];
  }

  void _onDaySelected(DateTime selectedDay, DateTime focusedDay) {
    if (!isSameDay(_selectedDay, selectedDay)) {
      setState(() {
        _selectedDay = selectedDay;
        _focusedDay = focusedDay;
        _selectedEvents = _getEventsForDay(selectedDay);
      });
    }
  }

  void _retryLoadTasks() {
    setState(() {
      _tasksFuture = widget.cropId != null
          ? _taskService.getTasksByCrop(widget.cropId!)
          : _taskService.getAllTasks();
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text("Task Calendar")),
      body: FutureBuilder<List<Task>>(
        future: _tasksFuture,
        builder: (context, snapshot) {
          if (snapshot.connectionState == ConnectionState.waiting) {
            return const Center(child: CircularProgressIndicator());
          } else if (snapshot.hasError) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(Icons.error, size: 48, color: Colors.red),
                  const SizedBox(height: 16),
                  Text(
                    'Failed to load tasks: ${snapshot.error}',
                    textAlign: TextAlign.center,
                    style: const TextStyle(color: Colors.red),
                  ),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: _retryLoadTasks,
                    child: const Text('Retry'),
                  ),
                ],
              ),
            );
          } else if (snapshot.hasData) {
            final tasks = snapshot.data!;
            if (tasks.isEmpty) {
              return const Center(child: Text('No tasks found.'));
            }
            _events = {};
            for (var task in tasks) {
              final day = DateTime(
                task.dueDate.year,
                task.dueDate.month,
                task.dueDate.day,
              );
              if (_events[day] == null) {
                _events[day] = [];
              }
              _events[day]!.add(task);
            }
            _selectedEvents = _getEventsForDay(_selectedDay!);

            return Column(
              children: [
                TableCalendar(
                  firstDay: DateTime.utc(2020, 1, 1),
                  lastDay: DateTime.utc(2030, 12, 31),
                  focusedDay: _focusedDay,
                  selectedDayPredicate: (day) => isSameDay(_selectedDay, day),
                  onDaySelected: _onDaySelected,
                  eventLoader: _getEventsForDay,
                  calendarBuilders: CalendarBuilders(
                    markerBuilder: (context, date, events) {
                      if (events.isNotEmpty) {
                        return Positioned(
                          right: 1,
                          bottom: 1,
                          child: _buildEventsMarker(date, events),
                        );
                      }
                      return null;
                    },
                  ),
                ),
                const SizedBox(height: 8.0),
                Expanded(
                  child: ListView.builder(
                    itemCount: _selectedEvents.length,
                    itemBuilder: (context, index) {
                      final task = _selectedEvents[index];
                      return CheckboxListTile(
                        title: Text(task.taskType),
                        subtitle: Text(
                          'Due: ${task.dueDate.toLocal().toString().split(' ')[0]}',
                        ),
                        value: task.completed,
                        onChanged: (bool? value) {
                          if (value == true) {
                            // By right, we should call the service to update the task
                            // and then reload the data.
                            // For simplicity, we just update the UI for now.
                            setState(() {
                              // This is not the right way to update the state.
                              // A proper implementation would update the task in the backend
                              // and then refetch the tasks.
                            });
                          }
                        },
                      );
                    },
                  ),
                ),
              ],
            );
          } else {
            return const Center(child: Text('No tasks found.'));
          }
        },
      ),
    );
  }

  Widget _buildEventsMarker(DateTime date, List events) {
    return Container(
      decoration: BoxDecoration(shape: BoxShape.circle, color: Colors.blue),
      width: 16.0,
      height: 16.0,
      child: Center(
        child: Text(
          '${events.length}',
          style: TextStyle().copyWith(color: Colors.white, fontSize: 12.0),
        ),
      ),
    );
  }
}
