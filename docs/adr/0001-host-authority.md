# ADR 0001 — One local posting authority per business installation
Status: proposed for prototype validation.

Concurrent counters need consistent stock and invoice numbers through internet outages. Use a host-owned SQLite database and a command API. Network filesystem locking and durability vary across implementations. Reject direct shared-file access. Multi-master replication would need fiscal sequence partitioning and stock allocation before safe checkout. Defer it until disconnected posting is a measured business requirement. Host failure therefore suspends final posting on dependent terminals. [SQLite network guidance](https://sqlite.org/useovernet.html)
