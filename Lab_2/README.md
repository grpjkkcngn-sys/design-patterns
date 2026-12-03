# Port Management System (Lab 2)

## Опис та SOLID принципи (для захисту викладачу)
1. **Single Responsibility Principle (SRP)**: Кожен клас відповідає виключно за свою зону: `Port` керує локацією та списком кораблів, `Ship` керує транспортуванням і обмеженнями вантажу, `Container` обчислює споживання пального, а `ShipConfig` інкапсулює ліміти корабля.
2. **Open/Closed Principle (OCP)**: Клас `Container` є абстрактним. Додавання нових типів контейнерів (наприклад, токсичних чи вибухонебезпечних) відбувається через успадкування без зміни коду `Ship` чи `Port`.
3. **Liskov Substitution Principle (LSP)**: `RefrigeratedContainer` та `LiquidContainer` успадковують `HeavyContainer`, а той — `Container`. Усі підкласи коректно підставляються у методи `load()`, `unLoad()` та розрахунок пального через базовий тип `Container`.
4. **Interface Segregation Principle (ISP)**: Інтерфейси розділені на `IPort` та `IShip`, щоб класи реалізовували лише релевантні для них методи.
5. **Dependency Inversion Principle (DIP)**: Взаємодія побудована навколо абстракцій (`Container`, `IPort`, `IShip`), а створення конкретних типів контейнерів винесено у `ContainerFactory`.
