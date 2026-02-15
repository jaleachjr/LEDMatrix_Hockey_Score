# NHL Wildcard Standings Plugin for LEDMatrix

Display current NHL wildcard standings on your LED matrix display, showing division leaders and wildcard positions with detailed statistics.

![License](https://img.shields.io/badge/license-GPL--3.0-blue.svg)
![Version](https://img.shields.io/badge/version-1.0.0-green.svg)
![LEDMatrix](https://img.shields.io/badge/LEDMatrix-%3E%3D2.0.0-orange.svg)

## Features

- **Real-time NHL Standings**: Fetches current standings from the official NHL API
- **Wildcard Tracking**: Highlights wildcard playoff positions
- **Conference Display**: Show Eastern, Western, or both conferences
- **Division Leaders**: Optional display of division leaders
- **Customizable Colors**: Configure colors for different elements
- **Smart Caching**: Reduces API calls with intelligent caching
- **Configurable Updates**: Set update intervals to balance freshness and performance

## Display Information

The plugin uses a **scrolling 3-panel format** (similar to hockey scoreboards) where each matchup takes up 192 pixels (3 x 64-pixel panels):

**Layout per matchup:**
- **Left Panel (64px)**: Team 1 logo/info (abbreviation, rank, record)
- **Middle Panel (64px)**: Stats comparison (points, division matchup)
- **Right Panel (64px)**: Team 2 logo/info (abbreviation, rank, record)

**Information displayed:**
- Conference rank (#1, #2, etc.)
- Team abbreviation (3 letters)
- Win-Loss-OT record (W-L-OT format)
- Total Points
- Division vs Division matchup

Wildcard teams are highlighted in orange (configurable) to make playoff positions easy to identify. The display automatically scrolls horizontally to show all matchups.

## Installation

### Via LEDMatrix Plugin Manager (Recommended)

1. Open the LEDMatrix web interface (`http://your-pi-ip:5000`)
2. Navigate to **Plugin Manager** tab
3. In the "Install from GitHub" section:
   - Enter repository URL: `https://github.com/YOUR_USERNAME/nhl-wildcard-standings`
   - Click **Install**
4. Enable the plugin in the Plugin Manager
5. Configure settings in **Plugin Settings** tab

### Manual Installation

1. Clone or download this repository:
   ```bash
   cd /path/to/LEDMatrix/plugins/
   git clone https://github.com/YOUR_USERNAME/nhl-wildcard-standings.git
   ```

2. Install dependencies:
   ```bash
   cd nhl-wildcard-standings
   pip install -r requirements.txt --break-system-packages
   ```

3. Enable the plugin in your LEDMatrix configuration:
   ```json
   {
     "nhl-wildcard-standings": {
       "enabled": true
     }
   }
   ```

4. Restart the LEDMatrix service:
   ```bash
   sudo systemctl restart ledmatrix
   ```

## Configuration

### Basic Configuration

Add this to your LEDMatrix `config.json`:

```json
{
  "nhl-wildcard-standings": {
    "enabled": true,
    "update_interval": 1800,
    "display_duration": 20,
    "conference": "Both",
    "teams_to_display": 8
  }
}
```

### Advanced Configuration

```json
{
  "nhl-wildcard-standings": {
    "enabled": true,
    "update_interval": 1800,
    "display_duration": 20,
    "conference": "Both",
    "show_division_leaders": true,
    "teams_to_display": 8,
    "scroll_speed": 1.0,
    "team_color": [255, 255, 255],
    "stats_color": [200, 200, 200],
    "header_color": [0, 150, 255],
    "wildcard_color": [255, 165, 0]
  }
}
```

### Configuration Options

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `enabled` | boolean | `true` | Enable/disable the plugin |
| `update_interval` | integer | `1800` | Update interval in seconds (30 min) |
| `display_duration` | integer | `20` | Display duration in seconds |
| `conference` | string | `"Both"` | Conference to display: "Eastern", "Western", or "Both" |
| `show_division_leaders` | boolean | `true` | Show division leaders in standings |
| `teams_to_display` | integer | `8` | Number of teams per conference (3-16) |
| `scroll_speed` | number | `1.0` | Scroll animation speed (0.5-5.0) |
| `team_color` | array | `[255,255,255]` | RGB color for team names (white) |
| `stats_color` | array | `[200,200,200]` | RGB color for statistics (light gray) |
| `header_color` | array | `[0,150,255]` | RGB color for headers (blue) |
| `wildcard_color` | array | `[255,165,0]` | RGB color for wildcard teams (orange) |

## NHL Wildcard System

The NHL playoff system includes:
- **Division Leaders**: Top 3 teams in each division (6 total per conference)
- **Wildcard Teams**: Next 2 teams with highest points in each conference

This plugin helps you track which teams are in playoff position and which are fighting for wildcard spots.

## API Information

This plugin uses the official NHL API:
- **Endpoint**: `https://api-web.nhle.com/v1/standings/now`
- **Update Frequency**: Recommended 30 minutes (1800 seconds)
- **Data Cached**: Yes, to reduce API calls

## Troubleshooting

### Plugin Not Displaying

1. Check if plugin is enabled in Plugin Manager
2. Verify `enabled: true` in configuration
3. Check LEDMatrix logs for errors:
   ```bash
   journalctl -u ledmatrix -f
   ```

### No Standings Data

1. Verify internet connection on Raspberry Pi
2. Check if NHL API is accessible:
   ```bash
   curl https://api-web.nhle.com/v1/standings/now
   ```
3. Clear cache and restart:
   ```bash
   sudo systemctl restart ledmatrix
   ```

### Display Issues

1. Verify your LED matrix dimensions support the display
2. Adjust `teams_to_display` if content doesn't fit
3. Check font paths in your LEDMatrix installation

## Development

### Plugin Structure

```
nhl-wildcard-standings/
├── manifest.json           # Plugin metadata
├── manager.py              # Main plugin logic
├── requirements.txt        # Python dependencies
├── config_schema.json      # Configuration schema
└── README.md              # This file
```

### Testing

To test the plugin in development mode:

```bash
cd /path/to/LEDMatrix
python run.py --emulator
```

### Extending the Plugin

The plugin inherits from `BasePlugin` and implements:
- `update()`: Fetches standings data from NHL API
- `display()`: Renders standings on LED matrix
- `get_status()`: Returns plugin status information

## Contributing

Contributions are welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## License

This plugin is licensed under the GNU General Public License v3.0 - the same license as LEDMatrix.

See [LICENSE](LICENSE) for details.

## Credits

- **NHL API**: Official NHL statistics API
- **LEDMatrix**: [ChuckBuilds/LEDMatrix](https://github.com/ChuckBuilds/LEDMatrix)
- **Author**: James

## Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Join the [LEDMatrix Discord](https://discord.com/invite/uW36dVAtcT)

## Changelog

### Version 1.0.0 (2025-02-01)
- Initial release
- Display wildcard standings for both conferences
- Configurable colors and display options
- Smart caching with configurable update intervals
- Support for division leaders display

## Future Enhancements

Potential features for future versions:
- Team logos/icons
- Animated transitions between conferences
- Playoff bracket visualization
- Historical standings comparison
- "On the bubble" team highlighting
- Customizable stat columns (ROW, GF, GA, etc.)
