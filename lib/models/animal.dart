class Animal {
  const Animal({
    required this.id,
    required this.continentId,
    required this.imageAsset,
    required this.nameKey,
  });

  final String id;
  final String continentId;
  final String imageAsset;
  final String nameKey;
}

class Continent {
  const Continent({
    required this.id,
    required this.nameKey,
    required this.icon,
    required this.colorValue,
    required this.animals,
  });

  final String id;
  final String nameKey;
  final String icon;
  final int colorValue;
  final List<Animal> animals;
}
