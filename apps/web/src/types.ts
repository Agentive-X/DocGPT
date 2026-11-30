export interface DemoSection {
  heading: string;
  text: string;
}

export interface DemoNote {
  demo_id: string;
  label: string;
  sections: DemoSection[];
  notice: string;
}
